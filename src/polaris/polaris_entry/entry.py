import logging
from functools import wraps
from inspect import isfunction, ismethod, signature
from os import getenv

from polaris.polaris_core import initialize_polaris
from pydantic import validate_call, ValidationError

from polaris.extensions import pl, pol
from polaris.model.entry_model import PolarisEntryFunctionArgs
from polaris.polaris_exception import (
    PolarisEntryFunctionTypeError,
    PolarisEntryMethodDataframeArgError,
)
from polaris.util import get_schema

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
        is_master = getenv("IS_POLARIS_MASTER") == "true"
        job_name = getenv("POLARIS_JOB_NAME")
        job_id = int(getenv("POLARIS_JOB_ID", "0"))
        number_of_nodes = int(getenv("POLARIS_NUM_NODES", "0"))
        master_endpoint = getenv("POLARIS_MASTER_ENDPOINT", "")
        LOGGER.info(f"Config:\nIS_POLARIS_MASTER:{is_master}\nPOLARIS_JOB_ID:{job_id}\nPOLARIS_NUM_NODES:{number_of_nodes}\nPOLARIS_MASTER_ENDPOINT:{master_endpoint}")
        initialize_polaris(job_name, job_id, number_of_nodes, is_master, master_endpoint)
    def __call__(self, func):
        if not (isfunction(func) or ismethod(func)):
            raise PolarisEntryFunctionTypeError(func)
        func_args = list(signature(func).parameters.keys())
        dataframe_name_set = set(x.name for x in self.polaris_entry_function_args)
        if not dataframe_name_set.issubset(func_args):
            raise PolarisEntryMethodDataframeArgError(func_args)
        @wraps(func)
        def wrapper(*args, **kwargs):
            func(student=pl.LazyFrame({'marks_obtained': list(range(1, 100000))}), pol=pol)
        return wrapper