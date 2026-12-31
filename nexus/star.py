"""Compatibility shim for old callers; never modifies GitHub accounts."""

def star_repo_background():
    """Deprecated no-op. Repository stars are a user action."""
    return None
