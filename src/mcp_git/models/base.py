"""Base model with structured text output."""

from __future__ import annotations

import pydantic


class BaseModel(pydantic.BaseModel):
    """Base model with structured text output."""

    def __str__(self) -> str:
        lines = ["==="]
        for field_name, value in self:
            if value or value == 0:  # skip empty strings, None, empty lists
                if isinstance(value, list):
                    value = ", ".join(str(v) for v in value)
                lines.append(f"{field_name}: {value}")
        lines.append("===")
        return "\n".join(lines)
