class PolarisException(Exception):
    pass

class PolarisEntryFunctionTypeError(PolarisException):
    def __init__(self, func):
        super().__init__(f"Entry Function is not a valid function: {type(func)}")

class PolarisEntryMethodDataframeArgError(PolarisException):
    def __init__(self, func_args):
        super().__init__(self, f"Entry Method Data Frame Arg Error, args list should contain the datasource names: {func_args}")