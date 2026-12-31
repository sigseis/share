# ==============================================================================
# IMPORTS
# ==============================================================================

# ------------------------------------------------------------------------------
import argparse
from dataclasses import dataclass
from pathlib import Path

# ------------------------------------------------------------------------------
from common import fmt, proc

# ------------------------------------------------------------------------------
from just_rust.commands import DocCmd
from just_rust.utils import CargoToml

# ==============================================================================
# COMMAND
# ==============================================================================


# ------------------------------------------------------------------------------
@dataclass
class FormatCmd:
    check: bool

    # --------------------------------------------------------------------------
    def __init__(self, check: bool):
        self.check = check

    # --------------------------------------------------------------------------
    @classmethod
    def from_args(cls, args: argparse.Namespace):
        return cls(args.check)

    # --------------------------------------------------------------------------
    def run(self):
        # It can impact formatting if there are pending documentation changes.
        # As such, we should update the readmes before running formatting rules.
        DocCmd(CargoToml.read("Cargo.toml")).update_readme()

        # Format things that don't require special logic.
        check = ["--check"] if self.check else []
        proc.check(
            ["cargo", "fmt", "--all", check],
            ["just", "--fmt", check],
        )

        # Format markdown (annoyingly, --check doesn't show differences).
        fmt.markdown(Path.cwd(), check=self.check, ignore=["share/", "target/"])


# ==============================================================================
# FUNCTIONS
# ==============================================================================


# ------------------------------------------------------------------------------
def format(args: argparse.Namespace):
    FormatCmd.from_args(args).run()
