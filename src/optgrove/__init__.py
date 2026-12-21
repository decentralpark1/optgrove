"""optgrove: read command-line options. No dependencies."""
from .parser import (
    Option,
    OptionError,
    Parser,
)

__all__ = [
    "Option",
    "OptionError",
    "Parser",
]
__version__ = "0.1.0"
