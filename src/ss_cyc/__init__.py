"""ss-cyc package."""

__version__ = "0.1.0"

__all__ = ["WindowCapture", "__version__"]


def __getattr__(name: str):
    if name == "WindowCapture":
        from .capture import WindowCapture

        return WindowCapture
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
