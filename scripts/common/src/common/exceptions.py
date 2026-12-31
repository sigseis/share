# ==============================================================================
# TYPES
# ==============================================================================


# ------------------------------------------------------------------------------
class ProxyException(Exception):
    hint: str | None

    def __init__(self, error: str, hint: str | None = None) -> None:
        self.hint = hint
        super().__init__(error)


# ------------------------------------------------------------------------------
class ScaredException(ProxyException):
    def __init__(self, error: str) -> None:
        super().__init__(
            error, hint="you can run this command again with --brave to allow this"
        )
