# ==============================================================================
# IMPORTS
# ==============================================================================

# ------------------------------------------------------------------------------
import argparse
from dataclasses import dataclass
from pathlib import Path

# ------------------------------------------------------------------------------
from common import console, proc
from common.console import Style

# ------------------------------------------------------------------------------
from just_rust.utils import CargoToml

# ==============================================================================
# CONSTANTS
# ==============================================================================


# ------------------------------------------------------------------------------
LICENSE_SUMMARY = {
    "MIT OR Apache-2.0": "Licensed under either the **Apache License, Version 2.0** or **MIT license**, at your option."
}

# ==============================================================================
# COMMAND
# ==============================================================================


# ------------------------------------------------------------------------------
@dataclass
class DocCmd:
    document_private_items: bool
    open: bool
    package: str | None
    toml: CargoToml
    verbose: bool

    # --------------------------------------------------------------------------
    def __init__(
        self,
        toml: CargoToml,
        document_private_items: bool = False,
        open: bool = False,
        package: str | None = None,
        verbose: bool = False,
    ):
        self.document_private_items = document_private_items
        self.open = open
        self.package = package
        self.toml = toml
        self.verbose = verbose

    # --------------------------------------------------------------------------
    @classmethod
    def from_args(cls, args: argparse.Namespace):
        return cls(
            CargoToml.read("Cargo.toml"),
            document_private_items=args.document_private_items,
            open=args.open,
            package=args.package,
            verbose=args.verbose,
        )

    # --------------------------------------------------------------------------
    def update_readme(self):
        # Find the "main crate", and see if it has markdown templates.
        project_name = self.toml.name
        git_root = Path.cwd()
        main_crate_root = git_root
        if self.toml.workspace:
            main_crate_root = git_root / project_name

        # Find the various template markdown files.
        src_overview = main_crate_root / "src/OVERVIEW.md"
        src_details = main_crate_root / "src/DETAILS.md"
        src_readme = main_crate_root / "src/README.md"
        if not src_overview.exists():
            return

        # Let the user know that we're doing this.
        console.log("=== Building project README.md files", styles=Style.BRIGHT)

        # Update the docs.rs readme file to combine the two parts.
        with open(src_readme, "w") as readme:
            continuation = False
            for file in [src_overview, src_details]:
                if not file.exists():
                    continue
                if continuation:
                    readme.write("\n")
                continuation = True
                with open(file, "r") as part:
                    readme.write(part.read())

        # Update the git readme using only the overview.
        git_readme = git_root / "README.md"
        with open(git_readme, "w") as readme:
            readme.write('<div align="center">\n')
            readme.write(
                f'    <a href="https://crates.io/crates/{project_name}"><img src="https://img.shields.io/crates/v/{project_name}.svg" alt="crates.io"></a>\n'
            )
            readme.write(
                f'    <a href="https://crates.io/crates/{project_name}"><img src="https://img.shields.io/crates/d/{project_name}.svg" alt="Downloads"></a>\n'
            )
            if self.toml.repository:
                readme.write(
                    f'    <a href="{self.toml.repository}/blob/main/CHANGELOG.md"><img src="https://img.shields.io/badge/changelog-view-blue" alt="Changelog"></a>\n'
                )
            readme.write(
                f'    <a href="https://docs.rs/{project_name}"><img src="https://docs.rs/{project_name}/badge.svg" alt="docs.rs"></a>\n'
            )
            readme.write(
                f'    <a href="https://deps.rs/crate/{project_name}/latest"><img src="https://deps.rs/crate/{project_name}/latest/status.svg" alt="deps.rs"></a>\n'
            )
            readme.write("</div>\n\n")
            readme.write(f"# {project_name}\n")
            with open(src_overview, "r") as overview:
                for line in overview:
                    if line.strip().startswith("# "):
                        continue
                    readme.write(line)
            if self.toml.license:
                summary = LICENSE_SUMMARY.get(self.toml.license)
                if summary:
                    readme.write("\n## License\n\n")
                    readme.write(f"{summary}\n")

    # --------------------------------------------------------------------------
    def _generate_and_test(self, package: str, allow_open: bool):
        document_private_items = (
            ["--document-private-items"] if self.document_private_items else []
        )
        verbose = [] if self.verbose else ["--quiet"]
        open = ["--open"] if self.open and allow_open else []
        proc.check(
            [
                "cargo",
                "+nightly",
                "rustdoc",
                "--package",
                package,
                "--all-features",
                open,
                verbose,
                "--",
                "--cfg",
                "docsrs",
                document_private_items,
            ],
            ["cargo", "+nightly", "docs-rs", "--package", package],
        )

    # --------------------------------------------------------------------------
    def generate_and_test(self):
        for package in self.toml.members:
            allow_open = bool(len(self.toml.members) == 1 or package == self.toml.name)
            self._generate_and_test(package, allow_open)

    # --------------------------------------------------------------------------
    def run(self):
        self.update_readme()
        self.generate_and_test()


# ==============================================================================
# FUNCTIONS
# ==============================================================================


# ------------------------------------------------------------------------------
def doc(args: argparse.Namespace):
    DocCmd.from_args(args).run()
