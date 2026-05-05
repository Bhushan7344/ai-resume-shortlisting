from __future__ import annotations

import json
from typing import Any, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


def coerce_model(model_cls: type[T], raw: Any) -> T:
    """Parse dict or JSON string into a Pydantic model."""
    if isinstance(raw, model_cls):
        return raw
    if isinstance(raw, str):
        data = json.loads(raw)
        return model_cls.model_validate(data)
    if isinstance(raw, dict):
        return model_cls.model_validate(raw)
    raise TypeError(f"Cannot coerce {type(raw)!r} to {model_cls.__name__}")
