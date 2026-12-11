from dataclasses import fields, is_dataclass
from types import NoneType, UnionType
from typing import Any, Union, get_args, get_origin, get_type_hints
import logging

LOGGER = logging.getLogger(__name__)

def get_schema(cls: type) -> dict[str, Any]:
    if not (isinstance(cls, type) and is_dataclass(cls)):
        LOGGER.warning(f"Not dataclass type: {cls}")
        return {}

    hints = get_type_hints(cls)
    schema: dict[str, Any] = {}

    for f in fields(cls):
        field_type = hints[f.name]

        # 1. Unwrap Optional[T] / T | None so Optional[list[SubModel]] or Optional[SubModel] works
        if get_origin(field_type) in (Union, UnionType):
            non_none = [t for t in get_args(field_type) if t is not NoneType]
            if len(non_none) == 1:
                field_type = non_none[0]

        # 2. Check if it's a list (handles both list[...] and typing.List[...])
        if get_origin(field_type) is list:
            args = get_args(field_type)
            inner_type = args[0] if args else None

            if isinstance(inner_type, type) and is_dataclass(inner_type):
                # Represent list of dataclasses as a list containing the nested schema
                schema[f.name] = [get_schema(inner_type)]
            else:
                schema[f.name] = getattr(field_type, "__name__", str(field_type))

        # 3. Check if the field itself is a direct nested dataclass
        elif isinstance(field_type, type) and is_dataclass(field_type):
            schema[f.name] = get_schema(field_type)

        # 4. Primitive / standard field
        else:
            schema[f.name] = getattr(field_type, "__name__", str(field_type))

    return schema