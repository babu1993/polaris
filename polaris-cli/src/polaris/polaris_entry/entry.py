from functools import wraps
from inspect import isfunction, ismethod
from pydantic import validate_call, ValidationError
from polaris_core.polaris_exception import PolarisEntryFunctionTypeError
from polaris_core.util import get_schema

from polaris.model.entry_model import PolarisEntryFunctionArgs
import logging

LOGGER = logging.getLogger(__name__)

ARGS_SCHEMA = get_schema(PolarisEntryFunctionArgs)

class PolarisExecutor:

    @validate_call
    def validate_args(self, polaris_entry_function_args: PolarisEntryFunctionArgs):
        return polaris_entry_function_args

    def __init__(self, args=None):
        if args is None:
            args = []
        if not isinstance(args, dict):
            raise ValueError(f"Argument to PolarisExecutor must be a dictionaries with schema: {ARGS_SCHEMA}")
        try:
            polaris_entry_function_args = self.validate_args(args)
            LOGGER.info(f"Polaris entry function args: {polaris_entry_function_args}")
        except ValidationError as err:
            LOGGER.error(f"Argument must match schema: {ARGS_SCHEMA}")

    def __call__(self, func):

        if not (isfunction(func) or ismethod(func)):
            raise PolarisEntryFunctionTypeError(func)


        @wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)