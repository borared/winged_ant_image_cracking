"""Domain exceptions shared by core, services and API layers.

Each exception has a stable machine-readable ``code`` and an HTTP ``status``
so the API layer can map them to JSON responses without knowing the details.
"""


class WingedAntError(Exception):
    code = "WINGEDANT_ERROR"
    status = 400

    def __init__(self, message: str | None = None):
        super().__init__(message or self.__doc__ or self.code)
        self.message = message or (self.__doc__ or self.code).strip()


class ValidationError(WingedAntError):
    """Invalid input."""
    code = "VALIDATION_ERROR"
    status = 400


class InvalidImageError(WingedAntError):
    """The uploaded file is not a valid image."""
    code = "INVALID_IMAGE"
    status = 415


class CapacityExceededError(WingedAntError):
    """The message is too large to fit in this image."""
    code = "CAPACITY_EXCEEDED"
    status = 413


class NoHiddenDataError(WingedAntError):
    """No hidden message was found in this image."""
    code = "NO_HIDDEN_DATA"
    status = 422


class CorruptedPayloadError(WingedAntError):
    """The hidden data is corrupted or the image was modified (e.g. saved as JPEG)."""
    code = "CORRUPTED_PAYLOAD"
    status = 422


class InvalidPasswordError(WingedAntError):
    """Wrong password, or the data has been tampered with."""
    code = "INVALID_PASSWORD"
    status = 401


class UnknownAlgorithmError(WingedAntError):
    """Unknown algorithm."""
    code = "UNKNOWN_ALGORITHM"
    status = 400


class UnsupportedFileTypeError(WingedAntError):
    """This file type is not supported."""
    code = "UNSUPPORTED_FILE_TYPE"
    status = 415


class FileTooLargeError(WingedAntError):
    """The file exceeds the maximum allowed size."""
    code = "FILE_TOO_LARGE"
    status = 413


class IntegrityError(WingedAntError):
    """File integrity check failed (SHA-256 mismatch)."""
    code = "INTEGRITY_ERROR"
    status = 422
