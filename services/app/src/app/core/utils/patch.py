from typing import Any


def apply_patch(entity: Any, patch_data: dict[str, Any]) -> Any:
    for field, value in patch_data.items():
        setattr(entity, field, value)
    return entity
