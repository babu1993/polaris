class PolarisException(Exception):
    pass

class PolarisEntryFunctionTypeError(PolarisException):
    def __init__(self, func):
        super(f"Entry Function is not a valid function: {type(func)}")