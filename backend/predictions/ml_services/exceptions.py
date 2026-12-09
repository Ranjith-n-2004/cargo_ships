class ModelUnavailableError(RuntimeError):
    """Raised when a registered model or one of its artifacts is unavailable."""


class FeatureValidationError(ValueError):
    """Raised when model inputs do not match the verified training schema."""
