from functools import wraps
from inspect import isfunction, ismethod, signature
from pydantic import validate_call, ValidationError
from polaris.polaris_exception import (PolarisEntryFunctionTypeError,
    PolarisEntryMethodDataframeArgError)
from polaris.util import get_schema
from polaris.polaris_entry.polaris_dsl import parse_dsl
from polaris.model.entry_model import PolarisEntryFunctionArgs
from polaris.extensions import pl, pol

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
        # modified_func = parse_dsl(func)
        @wraps(func)
        def wrapper(*args, **kwargs):
            # modified_func(student=pol.LazyFrame({'marks_obtained': [1, 2, 3, 4, 5]}), pol=pol)
            func(student=pl.LazyFrame({'marks_obtained': list(range(1, 100000))}), pol=pol)
        return wrapper