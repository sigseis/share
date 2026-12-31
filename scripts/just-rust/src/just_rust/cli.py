# ==============================================================================
# IMPORTS
# ==============================================================================

# ------------------------------------------------------------------------------
import argparse

# ==============================================================================
# FUNCTIONS
# ==============================================================================


# ------------------------------------------------------------------------------
def _csv_list(input) -> list[str]:
    return [element.strip() for element in input.split(",")]


# ------------------------------------------------------------------------------
def _add_common_cargo_params(parser: argparse.ArgumentParser, with_docs: bool = False):
    parser.add_argument(
        "-p",
        "--package",
        type=str,
        default=None,
        help="the package to target from the workspace",
    )
    parser.add_argument(
        "--verbose", action="store_true", help="print more verbose command output"
    )

    feature = parser.add_argument_group("features")
    feature.add_argument(
        "--all-features",
        action="store_true",
        help="enable all features for this command",
    )
    feature.add_argument(
        "--features",
        type=_csv_list,
        default=[],
        help="enable specific features from a single CSV list",
    )

    targets = parser.add_argument_group("targets")
    targets.add_argument(
        "--bench", action="append", default=[], help="target a specific benchmark test"
    )
    targets.add_argument(
        "--benches", action="store_true", help="target all of the benchmark tests"
    )
    targets.add_argument(
        "--bin", action="append", default=[], help="target a specific binary"
    )
    targets.add_argument(
        "--bins", action="store_true", help="target all of the binaries"
    )
    if with_docs:
        targets.add_argument(
            "--docs", action="store_true", help="target the main library's doctests"
        )
    targets.add_argument(
        "--example",
        action="append",
        default=[],
        help="target a specific example binary",
    )
    targets.add_argument(
        "--examples", action="store_true", help="target all of the example binaries"
    )
    targets.add_argument("--lib", action="store_true", help="target the library crate")
    targets.add_argument(
        "--test", action="append", default=[], help="target a specific integration test"
    )
    targets.add_argument(
        "--tests", action="store_true", help="target all of the integration tests"
    )


# ------------------------------------------------------------------------------
def build(commands) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="just",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description="""
Runs proxied commands for managing Rust projects.

These commands are all common commands shared by every Rust project using this share repository.
There may be non-proxy (local) commands that this script are not aware of.

To see all possible commands, including the local ones, run `just --list`.
""",
    )
    parser.add_argument(
        "--declare-native-command", action="append", default=[], help=argparse.SUPPRESS
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    # sub-command: build
    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    build = subparsers.add_parser(
        "build",
        help="build the project binaries (libraries, binaries, tests, etc.)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description="""\
By default, running the `build` command will attempt to build:

- all packages
- all targets
- for every feature permutation

You can override the default selection with the command options (detailed below).

If you select targets which don't make sense to build over all feature permutations,
instead of permuting features, this command will simply enable all features.
""",
    )
    _add_common_cargo_params(build)
    build.set_defaults(func=commands.build)

    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    # sub-command: check
    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    check = subparsers.add_parser(
        "check",
        help="check that all of the targets pass basic rust checks",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description="""\
By default, running the `check` command will attempt to check:

- all packages
- all targets
- for every feature permutation

You can override the default selection with the command options (detailed below).

If you select targets which don't make sense to check over all feature permutations,
instead of permuting features, this command will simply enable all features.
""",
    )
    _add_common_cargo_params(check)
    check.set_defaults(func=commands.check)

    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    # sub-command: doc
    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    doc = subparsers.add_parser(
        "doc",
        help="build documentation for the entire project",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description="""\
By default, running the `doc` will build documentation for all packages.

If you request to --open the documentation after building, if there are multiple packages,
only the package matching the workspace name will be opened after building.
""",
    )
    doc.add_argument("--document-private-items", action="store_true")
    doc.add_argument("--open", action="store_true")
    doc.add_argument(
        "-p",
        "--package",
        type=str,
        help="the package to target from the workspace",
    )
    doc.add_argument("--verbose", action="store_true")
    doc.set_defaults(func=commands.doc)

    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    # sub-command: format
    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    format = subparsers.add_parser(
        "format",
        help="format all of the files of various formats in this project",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description="""\
Formatting will attempt to fix up as many file types as it understands.

In addition to that, if the main package contains template readme files
(OVERVIEW.md and DETAILS.md), those files will automatically be combined to form
README in the source directory (for docs.rs), as well as the main git README.

The main git README will also have repo badges and license information.
""",
    )
    format.add_argument(
        "--check", action="store_true", help="Just check if files would change"
    )
    format.set_defaults(func=commands.format)

    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    # sub-command: release
    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    release = subparsers.add_parser(
        "release",
        help="release a new version of the project",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description="""\
Create all of the resources needed to produce a package, and publish it.

1. Checks git repo status.
2. Checks modified file status.
3. Checks version status (against published data).
4. Checks git tag status.
5. Packages the new release.
6. Commits local changes and tags release.
7. Publishes package
8. Pushes git artifacts to the remote repo.

If you are doing something that's technically valid, but should be considered more
carefully, you will be met with an error initially (asking to provide the --brave option).

If this is your first time publishing this project, you will be required to provide
--first-publish.
""",
    )
    release.add_argument(
        "--brave",
        action="store_true",
        help="ensures the release script that the change is intentional",
    )
    release.add_argument(
        "--dry-run",
        action="store_true",
        help="don't actually make any changes to git or crates.io",
    )
    release.add_argument(
        "--first-publish",
        action="store_true",
        help="only provide this if this is the first time publishing this project",
    )
    release.add_argument(
        "--skip-tests",
        action="store_true",
        help="skip running tests for the release pipeline",
    )
    release.set_defaults(func=commands.release)

    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    # sub-command: test
    # - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - -
    test = subparsers.add_parser(
        "test",
        help="run all of the tests for this project across all dimensions",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description="""\
By default, running the `test` command will attempt to test as many possible things that is reasonable to test.

This may, in some cases, skip certain tests. For example, integration and miri tests take a long time,
so instead of running them across all configurations, this command runs them simply with --all-features.

Whether miri is run or not depends on if the Cargo.toml proclaims to forbid unsafe or not.

If you select specific targets or features, this command will only run Clippy and the targeted test.
""",
    )
    _add_common_cargo_params(test, with_docs=True)
    test.set_defaults(func=commands.test)

    return parser
