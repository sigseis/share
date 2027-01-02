# ==============================================================================
# IMPORTS
# ==============================================================================

# ------------------------------------------------------------------------------
import argparse
from dataclasses import dataclass

# ------------------------------------------------------------------------------
from common import console, proc, request
from common.console import Fore, Style
from common.exceptions import ProxyException, ScaredException
from packaging.version import Version

# ------------------------------------------------------------------------------
from just_rust.commands.test import TestCmd
from just_rust.utils import CargoToml

# ==============================================================================
# TYPES
# ==============================================================================


# ------------------------------------------------------------------------------
class ReleaseException(ProxyException):
    def __init__(self, error: str, hint: str | None = None) -> None:
        super().__init__(f"failed release: {error}", hint=hint)


# ==============================================================================
# COMMAND
# ==============================================================================


# ------------------------------------------------------------------------------
@dataclass
class ReleaseCmd:
    brave: bool
    dry_run: bool
    first_publish: bool
    skip_tests: bool
    toml: CargoToml

    # --------------------------------------------------------------------------
    def __init__(
        self,
        brave: bool,
        dry_run: bool,
        first_publish: bool,
        skip_tests: bool,
        toml: CargoToml,
    ):
        self.brave = brave
        self.dry_run = dry_run
        self.first_publish = first_publish
        self.skip_tests = skip_tests
        self.toml = toml

    # --------------------------------------------------------------------------
    @classmethod
    def from_args(cls, args: argparse.Namespace):
        return cls(
            args.brave,
            args.dry_run,
            args.first_publish,
            args.skip_tests,
            CargoToml.read("Cargo.toml", validate_workspace_deps=True),
        )

    # --------------------------------------------------------------------------
    def _check_file_status(self):
        missing_changes = ["Cargo.toml", "CHANGELOG.md"]
        allowed_changes = []
        unexpected_changes = []
        changes = proc.git(["status", "--porcelain", "--untracked-files=all"])
        for change in changes.splitlines():
            # Porcelain v1 puts the path after the two status characters and a space.
            change = change[3:]
            if change in missing_changes:
                missing_changes.remove(change)
                allowed_changes.append(change)
            else:
                unexpected_changes.append(change)
        if unexpected_changes:
            console.error(
                "unexpected changes (commit these separately):",
                styles=Fore.RED + Style.BRIGHT,
            )
            for change in unexpected_changes:
                console.error(f"- {change}")
            note = ""
            if allowed_changes:
                note = f" (exclude: {allowed_changes})"
            raise ReleaseException(
                "unexpected changes present in the repository",
                hint=f"commit and push these updates separately before release{note}",
            )
        if missing_changes:
            console.error(
                "missing changes (update these files):", styles=Fore.RED + Style.BRIGHT
            )
            for change in missing_changes:
                console.error(f"- {change}")
            raise ReleaseException(
                "missing required changes in the repository",
                hint="update the file(s) in question with the release information",
            )

    # --------------------------------------------------------------------------
    def run(self):
        # Check if the version number is actually different as expected.
        console.log(
            "=== Checking the live version against our local one", styles=Style.BRIGHT
        )
        live = request.json(
            f"https://crates.io/api/v1/crates/{self.toml.name}",
            headers={
                "User-Agent": f"{self.toml.name} release script",
            },
        )
        if self.first_publish:
            if not live.get("errors"):
                raise ReleaseException(
                    f"expected to be the first publish, but crates.io returned an existing crate for {self.toml.name}",
                    hint="did you mistakenly target the wrong name, or has someone taken it?",
                )
            if self.toml.version != "0.0.1" and not self.brave:
                raise ScaredException(
                    f"expected to be publishing an alpha release for the first time (0.0.1), but instead we found {self.toml.version}",
                )
        else:
            live_version = Version(live["crate"]["max_version"])
            if self.toml.version == live_version:
                raise ReleaseException(
                    f"current live version ({live_version}) is the same as the local version ({self.toml.version})",
                    hint="did you forget to update the local version number to a new build?",
                )
            if self.toml.version < live_version:
                raise ReleaseException(
                    f"current live version ({live_version}) is greater than the local version ({self.toml.version})",
                )
            if self.toml.version.major > live_version.major:
                if not self.brave:
                    raise ScaredException(
                        f"breaking change: major version bump from {live_version} to {self.toml.version}"
                    )
                if self.toml.version.major != live_version.major + 1:
                    raise ReleaseException(
                        f"current live version ({live_version}) is two major versions greater than the local version ({self.toml.version})"
                    )
                if self.toml.version.minor != 0 or self.toml.version.micro != 0:
                    raise ReleaseException(
                        f"the proposed local version ({self.toml.version}) contains a major bump, but does not reset minor and patch to 0"
                    )
            if self.toml.version.minor > live_version.minor:
                if not self.brave:
                    raise ScaredException(
                        f"breaking change: minor version bump from {live_version} to {self.toml.version}"
                    )
                if self.toml.version.minor != live_version.minor + 1:
                    raise ReleaseException(
                        f"current live version ({live_version}) is two minor versions greater than the local version ({self.toml.version})"
                    )
                if self.toml.version.micro != 0:
                    raise ReleaseException(
                        f"the proposed local version ({self.toml.version}) contains a minor bump, but does not reset patch to 0"
                    )

        # Check what files are changed in the current working directory.
        console.log(
            "=== Checking the modified files in the repository", styles=Style.BRIGHT
        )
        self._check_file_status()

        # Check the status of the git repo to ensure nothing is out of date.
        console.log(
            "=== Checking the status of the repository (branch, commits, tags, etc.)",
            styles=Style.BRIGHT,
        )
        current_branch = proc.git(["branch", "--show-current"])
        if current_branch != "main":
            raise ReleaseException(
                f"the git repo is not on the release branch (expected: 'main', on: '{current_branch}')",
                hint="run `git checkout main` to get back to the main branch",
            )
        proc.git(["fetch", "--quiet"])
        if proc.git(["rev-list", "--count", "HEAD..@{upstream}"]) != "0":
            raise ReleaseException(
                "the local branch is behind the remote branch - please pull first",
                hint="run `git pull` to pull and advance to the current HEAD",
            )
        if proc.git(["rev-list", "--count", "@{upstream}..HEAD"]) != "0":
            raise ReleaseException(
                "the local branch is ahead of the remote branch - please push first",
                hint="run `git push` to push changes to the remote repository",
            )
        target_tag = f"v{self.toml.version}"
        if proc.test(["git", "rev-parse", "-q", "--verify", f"refs/tags/{target_tag}"]):
            raise ReleaseException(
                f"the tag {target_tag} already exists - did something go wrong?"
            )

        # Now that we're sure it's time to release, run all our tests.
        if self.skip_tests:
            console.log("warning: ", styles=Fore.YELLOW + Style.BRIGHT, end="")
            console.log("skipping tests due to --skip-tests option")
        else:
            console.log(
                "=== Running test command to ensure quality before shipping",
                styles=Style.BRIGHT,
            )
            TestCmd(self.toml).run()

        # Check that we can actually build and package the crates (w/ dry-run publish).
        console.log(
            "=== Running initial dry-run package and publish", styles=Style.BRIGHT
        )
        cargo_target = []
        if self.toml.workspace:
            cargo_target = ["--workspace"]
        else:
            cargo_target = ["--package", self.toml.name]
        proc.check(
            ["cargo", "package", cargo_target, "--list", "--allow-dirty"],
        )
        proc.check(["cargo", "package", cargo_target, "--allow-dirty"])
        proc.check(
            ["cargo", "publish", cargo_target, "--dry-run", "--allow-dirty"],
        )

        # Check one final time just before actually doing anything serious.
        console.log(
            "=== Double-checking the modified files in the repository",
            styles=Style.BRIGHT,
        )
        self._check_file_status()

        # If this is --dry-run, go no further.
        if self.dry_run:
            console.log("warning: ", styles=Fore.YELLOW + Style.BRIGHT, end="")
            console.log("aborting remaining steps due to dry run")
            return

        # Commit and create tag for the new release.
        console.log("=== Committing files to git", styles=Style.BRIGHT)
        proc.git(["add", "Cargo.toml", "CHANGELOG.md"])
        proc.git(["diff", "--cached", "--check"])
        proc.git(["commit", "-m", f"Release {target_tag}"])

        # Package and publish clean repo with --dry-run
        console.log("=== Publishing to crates.io", styles=Style.BRIGHT)
        proc.check(["cargo", "package", cargo_target, "--list"])
        proc.check(["cargo", "package", cargo_target])
        proc.check(["cargo", "publish", cargo_target, "--dry-run"])

        # Tag and finally publish the release.
        console.log("=== Pushing changes and tags to remote", styles=Style.BRIGHT)
        proc.git(["tag", "-s", target_tag, "-m", f"Release {target_tag}"])
        proc.git(["tag", "-v", target_tag])
        proc.run(["cargo", "publish", cargo_target])
        proc.git(["push", "origin", "main"])
        proc.git(["push", "origin", target_tag])


# ==============================================================================
# FUNCTIONS
# ==============================================================================


# ------------------------------------------------------------------------------
def release(args: argparse.Namespace):
    ReleaseCmd.from_args(args).run()
