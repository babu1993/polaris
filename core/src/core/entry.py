
from functools import wraps
from inspect import isfunction, ismethod
from pydantic import validate_call
from polaris_exception import PolarisEntryFunctionTypeError

from dataframe import PolarisFrame
from model.entry_model import PolarisEntryFunctionArgs


class Polaris:
    @validate_call
    def __init__(self, polaris_entry_function_args: PolarisEntryFunctionArgs):
        print(polaris_entry_function_args)

    def __call__(self, func):

        if not (isfunction(func) or ismethod(func)):
            raise PolarisEntryFunctionTypeError(func)


        @wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)