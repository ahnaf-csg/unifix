"""The one assistant view: assistant:chat (CH-01, docs/05 §8).

POST only (GET gets 405) and signed-in only (signed_in_required: a signed-out
request goes to the login page, and a suspended account is signed out, VR-11).
JSON in ({"message"}, {"chip", "value"} or {"open"}), JSON out ({"html"}).
The CSRF token comes in the X-CSRFToken header, checked by Django's middleware.
"""

import json

from django.http import JsonResponse
from django.views.decorators.http import require_POST

from accounts.permissions import signed_in_required

from .intents import handle


@require_POST
@signed_in_required
def chat(request):
    try:
        payload = json.loads(request.body or b"{}")
    except ValueError:
        payload = {}
    if not isinstance(payload, dict):
        payload = {}
    return JsonResponse({"html": handle(request, payload)})
