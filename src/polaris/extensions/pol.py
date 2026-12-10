from polaris.extensions import pl

def __getattr__(name):
    if (name.startswith("__") and name.endswith("__")) or not getattr(pl, name):
        raise AttributeError(f"module {__name__} has no attribute {name}")
    def wrapper(*args, **kwargs):
        return pl.col(*args, **kwargs).polaris
    wrapper.__name__ = name
    wrapper.__qualname__ = f"{__name__}.{name}"
    return wrapper