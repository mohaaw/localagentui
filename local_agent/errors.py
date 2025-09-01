from __future__ import annotations


class UserVisibleError(Exception):
    """Errors that should be shown in a user-friendly way in the CLI."""


class LMStudioNotAvailable(UserVisibleError):
    """Raised when LM Studio server cannot be reached and no fallback is possible."""


class SafetyViolation(UserVisibleError):
    """Raised when a proposed action violates safety policy and cannot proceed."""

