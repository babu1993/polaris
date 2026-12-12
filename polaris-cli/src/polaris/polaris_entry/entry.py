from functools import wraps
from inspect import isfunction, ismethod, signature
from pydantic import validate_call, ValidationError
from polaris_core.polaris_exception import (PolarisEntryFunctionTypeError,
    PolarisEntryMethodDataframeArgError)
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
            self.polaris_entry_function_args = self.validate_args(args).input_args
            LOGGER.info(f"Polaris entry function args: {self.polaris_entry_function_args}")
        except ValidationError as err:
            LOGGER.error(f"Argument must match schema: {ARGS_SCHEMA}")
            raise err

    def __call__(self, func):
        if not (isfunction(func) or ismethod(func)):
            raise PolarisEntryFunctionTypeError(func)
        func_args = list(signature(func).parameters.keys())
        dataframe_name_set = set(x.name for x in self.polaris_entry_function_args)
        if not dataframe_name_set.issubset(func_args):
            raise PolarisEntryMethodDataframeArgError(func_args)
        @wraps(func)
        def wrapper(*args, **kwargs):
            func(*args, **kwargs)
        return wrapper