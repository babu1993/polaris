import polars as pl
from polars._typing import IntoExpr


@pl.api.register_lazyframe_namespace("polaris")
class PolarisDataframeExtension:
    def __init__(self, lf: pl.LazyFrame):
        self.lf = lf

    def shuffle(self, *target_exprs: IntoExpr) -> pl.LazyFrame:
        return self.lf