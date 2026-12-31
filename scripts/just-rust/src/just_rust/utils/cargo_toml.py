# ==============================================================================
# IMPORTS
# ==============================================================================

# ------------------------------------------------------------------------------
import tomllib
from dataclasses import dataclass

# ------------------------------------------------------------------------------
from common.exceptions import ProxyException
from packaging.version import Version

# ==============================================================================
# TYPES
# ==============================================================================


# ------------------------------------------------------------------------------
class InvalidCargoToml(ProxyException):
    def __init__(self, error: str, hint: str | None = None) -> None:
        super().__init__(f"invalid cargo toml: {error}", hint=hint)


# ------------------------------------------------------------------------------
@dataclass
class CargoToml:
    license: str | None
    members: list[str]
    name: str
    repository: str | None
    unsafe: bool
    version: Version
    workspace: bool

    # --------------------------------------------------------------------------
    def __init__(
        self,
        name: str,
        version: Version,
        license: str | None = None,
        members: list[str] | None = None,
        repository: str | None = None,
        unsafe: bool = True,
        workspace: bool = False,
    ):
        if members is None:
            members = []
        self.license = license
        self.members = members
        self.name = name
        self.repository = repository
        self.unsafe = unsafe
        self.version = version
        self.workspace = workspace

    # --------------------------------------------------------------------------
    @staticmethod
    def read(path: str, validate_workspace_deps: bool = False) -> CargoToml:
        with open(path, "r") as reader:
            cargo_toml = tomllib.loads(reader.read())

        # Get either the workspace or package configuration.
        members = []
        name = None
        package = cargo_toml.get("package")
        workspace = cargo_toml.get("workspace")
        root = cargo_toml
        if package:
            name = package.get("name")
            if not name:
                raise InvalidCargoToml(
                    "package toml found, but it did not contain a name for the package"
                )
        elif workspace:
            root = workspace
            members = workspace.get("members")
            package = workspace.get("package")
            if not package:
                raise InvalidCargoToml(
                    "workspace toml found, but it did not contain a workspace package section"
                )
            name = workspace.get("metadata", {}).get("just-rust", {}).get("primary")
            if not name:
                raise InvalidCargoToml(
                    "workspace toml found, but it did not contain a [workspace.metadata.just-rust] entry for the primary member"
                )
            if not name in members:
                raise InvalidCargoToml(
                    f"workspace toml found, the primary member listed ({name}) was not found in members ({members})"
                )
        else:
            raise InvalidCargoToml("not either a package or a workspace toml")
        unsafe = bool(
            root.get("lints", {}).get("rust", {}).get("unsafe_code") != "forbid"
        )

        # Extract the name and version from the package.
        package_version = package.get("version")
        if not package_version:
            raise InvalidCargoToml("toml file doesn't contain a package version")
        license = package.get("license")
        repository = package.get("repository")
        if not workspace:
            members = [name]

        # If there are local dependencies, validate the version numbers match.
        if workspace and validate_workspace_deps:
            invalid_deps = []
            deps = workspace["dependencies"]
            for dep_name in deps:
                dep_config = deps[dep_name]
                if not isinstance(dep_config, dict):
                    continue
                if dep_config.get("path") != dep_name:
                    continue
                if dep_config.get("version") != package_version:
                    invalid_deps.append(dep_name)
            if invalid_deps:
                raise InvalidCargoToml(
                    f"workspace toml contains local packages with mismatching versions: {invalid_deps}",
                    hint="did you forget to change the version of one of the packages in the workspace?",
                )

        return CargoToml(
            name,
            Version(package_version),
            license=license,
            members=members,
            repository=repository,
            workspace=bool(workspace),
            unsafe=unsafe,
        )
