from typing import Callable, Optional


def emit_event(callback: Optional[Callable], stage: str, message: str):

    if callback:
        callback({"stage": stage, "message": message})
