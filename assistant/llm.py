"""The language model call for the chat assistant (C-19, docs/05 §8).

The model only *reads* one typed message: it returns JSON {"intent", "fields"}
and nothing else is taken from it. It never writes to the database, never
calculates a number and never words an answer (docs/07, principle 1). Every
field it returns is checked again on the server (intents.py).

What it sees (NFR-03): the role's intents and their fields, the menu lists
below, today's date, the typed text and the intent in progress. Never a
complaint description, a name from the database or a password.

Any OpenAI-compatible /chat/completions service works (Groq, Gemini, Ollama),
set by LLM_BASE_URL, LLM_API_KEY and LLM_MODEL in .env. Any problem (no
settings, an error, a timeout, a reply that is not the expected JSON) gives
None, and the assistant falls back to chips.
"""

import json
import logging

import requests
from django.conf import settings
from django.utils import timezone

from accounts.models import User
from complaints.models import Category, Complaint, Department

logger = logging.getLogger(__name__)

LLM_TIMEOUT = 10  # seconds (docs/05 §8)


def llm_enabled():
    """True when all three settings are filled in; otherwise chips only."""
    return bool(settings.LLM_BASE_URL and settings.LLM_API_KEY and settings.LLM_MODEL)


def menu_lists():
    """The choices the model may use, as plain labels (no records, no names of people)."""
    from .intents import EXPLAIN_TOPICS, REPORTS  # intents.py imports this module, so import here

    return {
        "category": list(
            Category.objects.filter(is_active=True, department__is_active=True)
            .order_by("name")
            .values_list("name", flat=True)
        ),
        "building": [label for _, label in Complaint.Building.choices],
        "status": [label for _, label in Complaint.Status.choices],
        "priority": [label for _, label in Complaint.Priority.choices],
        "reason": [label for _, label in Complaint.RejectReason.choices],
        "visibility": ["Public", "Internal"],
        "stars": ["1", "2", "3", "4", "5"],
        "department": list(Department.objects.filter(is_active=True).order_by("name").values_list("name", flat=True)),
        "report": [label for _, label in REPORTS],
        "role": [label for _, label in User.Role.choices],
        "state": [label for _, label in User.AccountState.choices],
        "topic": [label for _, label in EXPLAIN_TOPICS],
    }


def system_prompt(role, state):
    """The instructions: the role's intents with their fields, the lists, today's date."""
    from .intents import CHIP_ONLY, INTENT_FIELDS, INTENT_HELP, ROLE_INTENTS

    intents = [intent for intent in ROLE_INTENTS[role] if intent not in CHIP_ONLY]
    used = {field for intent in intents for field in INTENT_FIELDS.get(intent, ())}
    lines = [
        "You read one message typed by a user of UniFix, a campus complaint system.",
        'Reply with JSON only: {"intent": "<intent>", "fields": {"<field>": "<value>"}}.',
        "Use only the intents and field names listed here. Copy values from the message;",
        "for a field with a list of choices use one of those choices exactly.",
        "Leave out every field the message does not give. Never invent a value.",
        'If the message asks for something that is not one of these intents, reply {"intent": "none", "fields": {}}.',
        "Never pick the closest intent instead: an action that is not listed here gets none (I-116).",
        f"Today is {timezone.localdate().isoformat()}. Write dates as YYYY-MM-DD.",
        "Tracking IDs look like UF-0003.",
        "",
        "Intents:",
    ]
    for intent in intents:
        fields = ", ".join(INTENT_FIELDS.get(intent, ())) or "none"
        lines.append(f"- {intent}: {INTENT_HELP[intent]}. Fields: {fields}")
    lines += ["", "Choices:"]
    for field, choices in menu_lists().items():
        if field == "reason" and "reject" not in intents:
            continue  # a free-text reason (reopen, reassign); the list is Reject's
        if field in used:
            lines.append(f"- {field}: {', '.join(choices)}")
    if state.get("intent"):
        lines += ["", f"The user is in the middle of: {state['intent']}"]
    return "\n".join(lines)


def call_service(body):
    return requests.post(
        f"{settings.LLM_BASE_URL}/chat/completions",
        headers={"Authorization": f"Bearer {settings.LLM_API_KEY}"},
        json=body,
        timeout=LLM_TIMEOUT,
    )


def json_object(text):
    """The JSON object in the reply, also when a model wraps it in ```json fences."""
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end < start:
        raise ValueError("no JSON object")
    return json.loads(text[start : end + 1])


def ask_model(system, text):
    """Send one system prompt and the typed text; the reply's JSON object, or None.

    Retries once without response_format when the service refuses it (HTTP 400).
    Any problem is logged by its kind only, never with what the user typed.
    """
    if not llm_enabled():
        return None
    body = {
        "model": settings.LLM_MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": text},
        ],
        "temperature": 0,
        "response_format": {"type": "json_object"},
    }
    try:
        response = call_service(body)
        if response.status_code == 400:
            # Some services or models refuse response_format: try once without it.
            response = call_service({key: value for key, value in body.items() if key != "response_format"})
        response.raise_for_status()
        data = json_object(response.json()["choices"][0]["message"]["content"])
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError) as error:
        status = getattr(getattr(error, "response", None), "status_code", "")
        logger.warning("Chat assistant: language model call failed (%s %s)", type(error).__name__, status)
        return None
    return data if isinstance(data, dict) else None


def parse_message(role, text, state):
    """Read `text` into {"intent": str, "fields": {name: str}}, or None (chips fallback).

    `role` is the user's role value; `state` is {"intent": ...} only (docs/05 §8).
    """
    data = ask_model(system_prompt(role, state), text)
    if data is None or not isinstance(data.get("intent"), str):
        return None
    fields = data.get("fields") or {}
    if not isinstance(fields, dict):
        return None
    clean = {}
    for name, value in fields.items():
        if value is True:  # e.g. "overdue": true
            value = "1"
        if isinstance(value, (str, int, float)) and not isinstance(value, bool) and str(value).strip():
            clean[str(name)] = str(value).strip()
    return {"intent": data["intent"].strip(), "fields": clean}


def parse_field(field, choices, text):
    """One waiting choice (docs/05 §8): which of `choices` (labels) the typed `text` means.

    The model sees only the field's name, its choice labels and the text. Returns
    the label it picked, or None; the caller checks it against the choices and the
    page's form again, so a wrong pick is never used.
    """
    system = "\n".join([
        "A user of UniFix, a campus complaint system, was asked for one value and typed an answer.",
        'Reply with JSON only: {"value": "<one choice, copied exactly>"}.',
        'If the answer does not clearly mean one of the choices, reply {"value": ""}. Never guess.',
        f"Field: {field}",
        "Choices: " + " | ".join(choices),
    ])
    data = ask_model(system, text)
    value = data.get("value") if data else None
    return value.strip() if isinstance(value, str) and value.strip() else None
