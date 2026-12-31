# ==============================================================================
# IMPORTS
# ==============================================================================

# ------------------------------------------------------------------------------
import argparse
import subprocess
import sys

# ------------------------------------------------------------------------------
from common import console, require
from common.console import Fore, Style
from common.exceptions import ProxyException, ScaredException

# ==============================================================================
# FUNCTIONS
# ==============================================================================


# ------------------------------------------------------------------------------
def _main(parser: argparse.ArgumentParser, deps: list[str]) -> int:
    try:
        require.tools(deps)
        args = parser.parse_args()
        return args.func(args)
    except subprocess.CalledProcessError as e:
        console.error("error: ", end="", styles=Fore.RED + Style.BRIGHT)
        console.error(
            f"subprocess failed with exit code: {e.returncode}",
            styles=Style.BRIGHT,
        )
        console.error("stderr: ", styles=Style.BRIGHT)
        console.error(f"{e.stderr}")
        return 1
    except ScaredException as e:
        console.error("danger: ", end="", styles=Fore.RED + Style.BRIGHT)
        console.error(f"{e}", styles=Style.BRIGHT)
        if e.hint:
            console.error(f"  hint: {e.hint}", styles=Style.DIM)
        return 1
    except ProxyException as e:
        console.error("error: ", end="", styles=Fore.RED + Style.BRIGHT)
        console.error(f"{e}", styles=Style.BRIGHT)
        if e.hint:
            console.error(f" hint: {e.hint}", styles=Style.DIM)
        return 1
    return 0


# ------------------------------------------------------------------------------
def main(parser: argparse.ArgumentParser, deps: list[str]):
    sys.exit(_main(parser, deps))
