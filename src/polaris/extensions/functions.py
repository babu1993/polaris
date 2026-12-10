from pathlib import Path

from polaris.extensions.registry import register_extension
from polars.plugins import register_plugin_function


PLUGIN_PATH = Path(__file__).parent.parent

@register_extension("mean")
def polaris_mean(expr):
    return register_plugin_function(
        plugin_path=PLUGIN_PATH,
        function_name="polaris_mean",
        args=expr,
        returns_scalar=True
    )