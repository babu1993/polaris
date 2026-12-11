from dataclasses import dataclass
from typing import List

from pydantic import Field
from polaris.model import NonEmptyString
from polaris_core.io.type import FileType

@dataclass(frozen=True)
class PolarisEntryFunctionArg:
    name: str = NonEmptyString
    path: str = NonEmptyString
    type: FileType = Field(default=FileType.CSV)

@dataclass(frozen=True)
class PolarisEntryFunctionArgs:
    input_args: List[PolarisEntryFunctionArg] = Field(min_length=1)