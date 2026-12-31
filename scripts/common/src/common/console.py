# ==============================================================================
# IMPORTS
# ==============================================================================

# ------------------------------------------------------------------------------
import sys
from io import StringIO

# ------------------------------------------------------------------------------
import colorama
from colorama import Back, Fore, Style

# ------------------------------------------------------------------------------
__all__ = ["Back", "Fore", "Style"]

# ==============================================================================
# FUNCTIONS
# ==============================================================================


# ------------------------------------------------------------------------------
def write(file, *args, styles: str = "", end: str = "\n", **kwargs):
    colorama.just_fix_windows_console()
    if styles and file.isatty():
        buffer = StringIO()
        buffer.write(styles)
        print(*args, file=buffer, **kwargs, end="")
        buffer.write(Style.RESET_ALL)
        print(buffer.getvalue(), file=file, end=end)
    else:
        print(*args, file=file, **kwargs)


# ------------------------------------------------------------------------------
def log(*args, styles: str = "", **kwargs):
    write(sys.stdout, *args, styles=styles, **kwargs)


# ------------------------------------------------------------------------------
def error(*args, styles: str = "", **kwargs):
    write(sys.stderr, *args, styles=styles, **kwargs)
