"""R5A diagnostics with separate synthetic and owner-authorized entry points."""
from .diagnostics import analyze
from .guarded import analyze_authorized

__all__ = ["analyze", "analyze_authorized"]
