# ==============================================================================
# IMPORTS
# ==============================================================================

# ------------------------------------------------------------------------------
import subprocess
from pathlib import Path

# ------------------------------------------------------------------------------
from common import console
from common.console import Style

# ==============================================================================
# FUNCTIONS
# ==============================================================================


# ------------------------------------------------------------------------------
def _flatten_list(list: list) -> list[str]:
    result = []
    for element in list:
        if isinstance(element, str):
            result.append(element)
        else:
            result.extend(_flatten_list(element))
    return result


# ------------------------------------------------------------------------------
def _run(
    command: list,
    capture_output: bool = True,
    check: bool = True,
    cwd: Path | None = None,
    echo: bool = True,
) -> subprocess.CompletedProcess:
    command = _flatten_list(command)
    if echo:
        console.log("=== Running " + " ".join(command), styles=Style.BRIGHT)
    return subprocess.run(
        command,
        check=check,
        capture_output=capture_output,
        cwd=cwd,
        text=True,
    )


# ------------------------------------------------------------------------------
def check(*commands, cwd: Path | None = None, echo: bool = True, quiet: bool = False):
    for command in commands:
        _run(command, capture_output=quiet, check=True, cwd=cwd, echo=echo)


# ------------------------------------------------------------------------------
def exec(
    command: list, cwd: Path | None = None, echo: bool = True, quiet: bool = False
) -> int:
    result = _run(command, capture_output=quiet, check=False, cwd=cwd, echo=echo)
    return result.returncode


# ------------------------------------------------------------------------------
def run(
    command: list,
    capture_output: bool = True,
    cwd: Path | None = None,
    echo: bool = True,
) -> str:
    result = _run(
        command, capture_output=capture_output, check=True, cwd=cwd, echo=echo
    )
    if not capture_output:
        return ""
    return result.stdout.rstrip()


# ------------------------------------------------------------------------------
def test(
    command: list, cwd: Path | None = None, echo: bool = True, quiet: bool = False
) -> bool:
    result = _run(command, capture_output=quiet, check=False, cwd=cwd, echo=echo)
    return result.returncode == 0


# ------------------------------------------------------------------------------
def git(
    args: list, capture_output: bool = True, cwd: Path | None = None, echo: bool = True
) -> str:
    return run(["git"] + args, capture_output=capture_output, cwd=cwd, echo=echo)
