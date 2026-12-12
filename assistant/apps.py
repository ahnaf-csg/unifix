from django.apps import AppConfig


class AssistantConfig(AppConfig):
    """C-19 chat assistant (Sprint 6, CR-18; docs/03 §8, docs/05 §8).

    No models of its own: the conversation lives in the session, and every
    change goes through the existing pages' forms and URLs.
    """

    name = "assistant"
