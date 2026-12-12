# UniFix

Campus service request and complaint management system for North South University (CSE327, Software Engineering).
Students report campus issues with photo, video or PDF evidence; complaints are checked for duplicates, routed to the responsible department, verified and resolved by department admins, and confirmed or reopened by the student.

**Team:** Sami Mohammad Abdullah, Ahnaf Tazwar Unmesh
**Stack:** Django, Django templates, vanilla CSS/JS, SQLite (development)
**Status:** Sprint 1 released as `v0.2-sprint1`; Sprint 2 (complaint submission and student pages) released as `v0.3-sprint2`; Sprint 3 (admin console and complaint lifecycle up to Resolved) released as `v0.4-sprint3`; Sprint 4 (confirm, reopen, rate, reassign, reject reasons, A-01 cards and tables, student records and user accounts) released as `v0.5-sprint4`; Sprint 5 (A-01 charts, SA-01 reports, top-bar search, polish) on `feature/sprint-5`, awaiting review

## Documentation

All planning lives in [`docs/`](docs/00_README.md). Start with the index. The data dictionary (`docs/05_data_dictionary.md`) is the source of truth for every name used in the code.

## Running locally

Requires Python 3.13. Commands are for Windows PowerShell. In Git Bash use `source .venv/Scripts/activate` and `cp`; on macOS/Linux use `python3 -m venv .venv`, `source .venv/bin/activate` and `cp`.

```
py -3.13 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env            # then set SECRET_KEY (command in the file)
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open http://localhost:8000. The Django admin panel is at http://localhost:8000/django-admin/ (Super Admin only).

Checks before a pull request:

```
python manage.py test
python docs/verify_docs.py
```

### Chat assistant (optional language model)

The chat assistant ("Ask UniFix", C-19) works without any AI service: leave `LLM_API_KEY` empty and every request is made with chips. To let it read typed messages, set three values in `.env` (any OpenAI-compatible `/chat/completions` service). The model only turns a message into a request; it never changes data or writes answers. Typed messages are sent to that service, so never type passwords or personal details.

| Service | `LLM_BASE_URL` | `LLM_API_KEY` | `LLM_MODEL` (check the service's current list) |
|---|---|---|---|
| Groq (free tier) | `https://api.groq.com/openai/v1` | a key from console.groq.com | a chat model with JSON mode, e.g. `openai/gpt-oss-20b` or `llama-3.3-70b-versatile` |
| Gemini | `https://generativelanguage.googleapis.com/v1beta/openai` | a key from Google AI Studio | e.g. `gemini-2.5-flash` |
| Ollama (local, no key) | `http://localhost:11434/v1` | any non-empty text, e.g. `ollama` | a model you have pulled, e.g. `llama3.2` (`ollama list`) |

List a service's models (PowerShell, Groq shown):

```
$env:LLM_API_KEY = "<your key>"
curl.exe -s -H "Authorization: Bearer $env:LLM_API_KEY" https://api.groq.com/openai/v1/models
```

Restart `runserver` after changing `.env`. If the service is down, slow (over 10 s) or refuses the request, the chat shows "I didn't catch that. Pick one:" with the chips; the server log shows only the error type. Never commit `.env`.

### Demo accounts

Created by `python manage.py seed_demo` (local development only). All share the password `unifix-demo-2026`.

| Role | Email |
|---|---|
| Super Admin | `superadmin@northsouth.edu` |
| Dept Admin, Facilities Management | `fac.admin@northsouth.edu` |
| Dept Admin, IT Services | `it.admin@northsouth.edu` |
| Dept Admin, Housekeeping | `hk.admin@northsouth.edu` |
| Dept Admin, Security | `sec.admin@northsouth.edu` |
| Student (Rafiq Hasan) | `rafiq.hasan@northsouth.edu` |

Nine more students are listed in `complaints/management/commands/seed_demo.py`.
