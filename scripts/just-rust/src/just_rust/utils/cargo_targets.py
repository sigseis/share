# ==============================================================================
# IMPORTS
# ==============================================================================

# ------------------------------------------------------------------------------
import argparse
from dataclasses import dataclass

# ------------------------------------------------------------------------------
from common.exceptions import ProxyException

# ==============================================================================
# TYPES
# ==============================================================================


# ------------------------------------------------------------------------------
class InvalidCargoTargets(ProxyException):
    def __init__(self, error: str) -> None:
        super().__init__(f"invalid cargo targets: {error}")


# ------------------------------------------------------------------------------
@dataclass
class CargoTargets:
    bench: list[str]
    benches: bool
    bin: list[str]
    bins: bool
    docs: bool
    example: list[str]
    examples: bool
    features: list[str] | str
    lib: bool
    package: str | None
    test: list[str]
    tests: bool

    # --------------------------------------------------------------------------
    def __init__(
        self,
        bench: list[str] | None = None,
        benches: bool = False,
        bin: list[str] | None = None,
        bins: bool = False,
        docs: bool = False,
        example: list[str] | None = None,
        examples: bool = False,
        features: list[str] | str = "auto",
        lib: bool = False,
        package: str | None = None,
        test: list[str] | None = None,
        tests: bool = False,
    ):
        if bench is None:
            bench = []
        if bin is None:
            bin = []
        if example is None:
            example = []
        if features is None:
            features = []
        if test is None:
            test = []
        self.bench = bench
        self.benches = benches
        self.bin = bin
        self.bins = bins
        self.docs = docs
        self.example = example
        self.examples = examples
        self.features = features
        self.lib = lib
        self.package = package
        self.test = test
        self.tests = tests

    # --------------------------------------------------------------------------
    @classmethod
    def all(cls) -> CargoTargets:
        return cls()

    # --------------------------------------------------------------------------
    @classmethod
    def from_args(cls, args: argparse.Namespace) -> CargoTargets:
        docs = False
        if hasattr(args, "docs"):
            docs = args.docs
        features = "auto"
        if args.all_features:
            features = "all"
        elif args.features:
            features = args.features
        return cls(
            bench=args.bench,
            benches=args.benches,
            bin=args.bin,
            bins=args.bins,
            docs=docs,
            example=args.example,
            examples=args.examples,
            features=features,
            lib=args.lib,
            package=args.package,
            test=args.test,
            tests=args.tests,
        )

    # --------------------------------------------------------------------------
    def cli(
        self, package: bool = True, targets: bool = True, features: bool = True
    ) -> list[str]:
        cli_package = []
        if self.package is not None:
            cli_package = ["--package", self.package]

        can_powerset = True
        cli_targets = []
        for bench in self.bench:
            can_powerset = False
            cli_targets += ["--bench", bench]
        if self.benches:
            cli_targets.append("--benches")
        for bin in self.bin:
            can_powerset = False
            cli_targets += ["--bin", bin]
        if self.bins:
            cli_targets.append("--bins")
        if self.docs:
            can_powerset = False
            cli_targets.append("--docs")
        for example in self.example:
            can_powerset = False
            cli_targets += ["--example", example]
        if self.examples:
            cli_targets.append("--examples")
        if self.lib:
            cli_targets.append("--lib")
        for test in self.test:
            can_powerset = False
            cli_targets += ["--test", test]
        if self.tests:
            cli_targets.append("--tests")
        if not cli_targets:
            cli_targets.append("--all-targets")

        cli_features = []
        if isinstance(self.features, str):
            if self.features == "all":
                cli_features = ["--all-features"]
            elif self.features == "auto":
                if can_powerset:
                    cli_features = ["--feature-powerset"]
                else:
                    cli_features = ["--all-features"]
            else:
                raise InvalidCargoTargets(
                    f"unexpected feature property: {self.features}"
                )
        else:
            cli_features = ["--features", ",".join(self.features)]

        cli = []
        if package:
            cli += cli_package
        if targets:
            cli += cli_targets
        if features:
            cli += cli_features
        return cli
