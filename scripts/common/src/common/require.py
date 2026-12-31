# ==============================================================================
# IMPORTS
# ==============================================================================

# ------------------------------------------------------------------------------
import shutil
from dataclasses import dataclass

# ------------------------------------------------------------------------------
from common import console
from common.console import Fore, Style
from common.exceptions import ProxyException

# ==============================================================================
# TYPES
# ==============================================================================


# ------------------------------------------------------------------------------
@dataclass
class Dependency:
    name: str
    hint: str


# ------------------------------------------------------------------------------
class MissingDependenciesError(ProxyException):
    def __init__(self, missing: list[Dependency]) -> None:
        self.missing = missing
        super().__init__(
            f"Missing {len(missing)} dependencies",
            hint="install the missing dependencies and then try again",
        )


# ------------------------------------------------------------------------------
class UnknownDependencyError(ProxyException):
    def __init__(self, name: str) -> None:
        self.unknown = name
        super().__init__(
            f"Unknown dependency: {name}",
            hint="add the dependency to the `require.py` file so that it can be tracked",
        )


# ==============================================================================
# CONSTANTS
# ==============================================================================

# ------------------------------------------------------------------------------
KNOWN_DEPENDENCIES = [
    Dependency("cargo", "https://rust-lang.org/learn/get-started/"),
    Dependency("cargo-docs-rs", "`cargo install --locked cargo-docs-rs`"),
    Dependency("cargo-hack", "`cargo install --locked cargo-hack`"),
    Dependency("cargo-miri", "`cargo install --locked cargo-miri`"),
    Dependency("cargo-semver-checks", "`cargo install --locked cargo-semver-checks`"),
    Dependency("git", "`apt install git`"),
    Dependency("just", "`cargo install --locked just`"),
    Dependency("prettier", "`apt install prettier`"),
    Dependency("rustdoc", "https://rust-lang.org/learn/get-started/"),
    Dependency("uv", "`cargo install --locked uv`"),
]

# ==============================================================================
# FUNCTIONS
# ==============================================================================


# ------------------------------------------------------------------------------
def _get_dependency(name: str) -> Dependency:
    try:
        return next(dep for dep in KNOWN_DEPENDENCIES if dep.name == name)
    except StopIteration:
        raise UnknownDependencyError(name)


# ------------------------------------------------------------------------------
def tools(commands: list[str]):
    missing = []
    for dependency in map(_get_dependency, commands):
        if not shutil.which(dependency.name):
            missing.append(dependency)
    if missing:
        console.error(
            f"missing {len(missing)} required project dependencies:",
            styles=Fore.RED + Style.BRIGHT,
        )
        for dep in missing:
            console.error(f"- {dep.name}: {dep.hint}")
        raise MissingDependenciesError(missing)
