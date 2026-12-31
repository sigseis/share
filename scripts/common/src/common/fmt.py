# ==============================================================================
# IMPORTS
# ==============================================================================

# ------------------------------------------------------------------------------
import difflib
import shutil
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory

# ------------------------------------------------------------------------------
from colorama import Fore, Style

# ------------------------------------------------------------------------------
from common import console, proc
from common.exceptions import ProxyException

# ==============================================================================
# TYPES
# ==============================================================================


# ------------------------------------------------------------------------------
class FormattingException(ProxyException):
    def __init__(self, error: str, hint: str | None = None) -> None:
        super().__init__(f"failed formatting: {error}", hint=hint)


# ==============================================================================
# FUNCTIONS
# ==============================================================================


# ------------------------------------------------------------------------------
def _markdown_check(source_path: Path, ignore_file: str):
    with TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)

        # Copy and format the markdown files into our temporary directory.
        for file in source_path.rglob("*.md"):
            if file.is_file():
                target_path = temp_path / file.relative_to(source_path)
                target_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(file, target_path)
        _markdown_write(temp_path, ignore_file)

        # If things reformatted, let's print the differences.
        num_files = 0
        for file in source_path.rglob("*.md"):
            if not file.is_file():
                continue

            relative_path = file.relative_to(source_path)
            target_path = temp_path / relative_path
            with (
                open(file, "r") as source_file,
                open(target_path, "r") as target_file,
            ):
                source_lines = source_file.readlines()
                temp_path_lines = target_file.readlines()
                if source_lines == temp_path_lines:
                    continue
                num_files += 1
                console.error(
                    f"formatting issues found: {relative_path}",
                    styles=Style.BRIGHT + Fore.YELLOW,
                )
                diff = difflib.unified_diff(
                    source_lines,
                    temp_path_lines,
                )
                console.error("".join(diff))
        if num_files != 0:
            raise FormattingException(
                f"found {num_files} unformatted markdown files",
                hint="run the format command without --check to fix these files",
            )


# ------------------------------------------------------------------------------
def _markdown_write(path: Path, ignore_file: str):
    if not path or path == "/":
        raise FormattingException("tried to prettify the entire root filesystem")
    proc.check(
        ["prettier", "--ignore-path", ignore_file, "--write", f"{path}/**/*.md"],
        cwd=path,
    )


# ------------------------------------------------------------------------------
def markdown(path: Path, check: bool = False, ignore: list[str] | None = None):
    if ignore is None:
        ignore = []
    with NamedTemporaryFile(mode="w", encoding="utf-8") as ignore_file:
        ignore_file.writelines(line + "\n" for line in ignore)
        ignore_file.flush()
        if check:
            _markdown_check(path, ignore_file.name)
        else:
            _markdown_write(path, ignore_file.name)
