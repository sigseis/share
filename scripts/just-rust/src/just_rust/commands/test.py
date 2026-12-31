# ==============================================================================
# IMPORTS
# ==============================================================================

# ------------------------------------------------------------------------------
import argparse
from dataclasses import dataclass

# ------------------------------------------------------------------------------
from common import proc

# ------------------------------------------------------------------------------
from just_rust.commands import DocCmd
from just_rust.utils import CargoTargets, CargoToml

# ==============================================================================
# COMMAND
# ==============================================================================


# ------------------------------------------------------------------------------
@dataclass
class TestCmd:
    targets: CargoTargets
    toml: CargoToml
    verbose: bool

    # --------------------------------------------------------------------------
    def __init__(
        self,
        toml: CargoToml,
        targets: CargoTargets | None = None,
        verbose: bool = False,
    ):
        if targets is None:
            targets = CargoTargets.all()
        self.targets = targets
        self.toml = toml
        self.verbose = verbose

    # --------------------------------------------------------------------------
    @classmethod
    def from_args(cls, args: argparse.Namespace):
        return cls(
            CargoToml.read("Cargo.toml"),
            CargoTargets.from_args(args),
            args.verbose,
        )

    # --------------------------------------------------------------------------
    def run(self):
        # We can run a more exhaustive suite of tests if we're targeting all
        # of the possible targets. If not, then we should just do what we can.
        targets = self.targets.cli()
        verbose = [] if self.verbose else ["--quiet"]
        if "--all-targets" in targets and not "--features" in targets:
            # It can impact doctests if there are pending documentation changes.
            # As such, we should update the readmes before running our tests.
            doc_cmd = DocCmd(self.toml)
            doc_cmd.update_readme()
            proc.check(
                [
                    "cargo",
                    "clippy",
                    "--all-targets",
                    "--all-features",
                    verbose,
                    "--",
                    "-D",
                    "warnings",
                ],
                ["cargo", "hack", "test", "--lib", "--feature-powerset", verbose],
                ["cargo", "test", "--doc", "--all-features", verbose],
                ["cargo", "test", "--test", "*", "--all-features", verbose],
            )
            if self.toml.unsafe:
                proc.check(
                    [
                        "cargo",
                        "+nightly",
                        "miri",
                        "test",
                        "--lib",
                        "--all-features",
                        verbose,
                    ],
                    [
                        "cargo",
                        "+nightly",
                        "miri",
                        "test",
                        "--doc",
                        "--all-features",
                        verbose,
                    ],
                )
            doc_cmd.generate_and_test()
        else:
            targets_only = self.targets.cli(features=False)
            proc.check(
                [
                    "cargo",
                    "clippy",
                    targets_only,
                    "--all-features",
                    verbose,
                    "--",
                    "-D",
                    "warnings",
                ],
                ["cargo", "hack", "test", targets, verbose],
            )


# ==============================================================================
# FUNCTIONS
# ==============================================================================


# ------------------------------------------------------------------------------
def test(args: argparse.Namespace):
    TestCmd.from_args(args).run()
