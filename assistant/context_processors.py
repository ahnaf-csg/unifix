"""Context for the chat panel on every page (CH-01, docs/05 §2, FB-22)."""

from .intents import check_done


def chat_panel(request):
    """chat_auto_open: true when a "✓ Done" line is waiting, so the panel opens by itself.

    check_done() looks for what the last card's post wrote (docs/05 §8); it does nothing
    unless a card was shown, so ordinary pages cost no query.
    """
    if not request.user.is_authenticated:
        return {}
    check_done(request)
    return {"chat_auto_open": bool(request.session.get("assistant_done"))}
