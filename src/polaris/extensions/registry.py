from types import FunctionType
from typing import TypeVar

from polaris.extensions import pl
from functools import partial

F = TypeVar("F", bound=FunctionType)

EXTENSION_REGISTRY = {}

def register_extension(name: str):
    def decorator(func: F) -> F:
        EXTENSION_REGISTRY[name] = func
        return func
    return decorator


@pl.api.register_expr_namespace("polaris")
class PolarisDataframeExtension:
    def __init__(self, expr: pl.Expr):
        self.expr = expr

    # def mean(self) -> pl.Expr:
    #     print("Reached Modified mean.....")
    #     return self.expr.mean()

    def __getattr__(self, item):
        print(f"Reached Modified {item}.....")
        func = partial(EXTENSION_REGISTRY[item], expr=self.expr)
        return func

