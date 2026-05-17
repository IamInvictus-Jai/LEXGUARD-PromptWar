class AppError(Exception):
    status_code: int = 500
    detail: str = "Internal server error"

    def __init__(self, detail: str | None = None):
        if detail:
            self.detail = detail
        super().__init__(self.detail)


class DocumentParsingError(AppError):
    status_code = 400
    detail = "Failed to parse document"


class UnsupportedFileTypeError(AppError):
    status_code = 400
    detail = "Unsupported file type"


class FileTooLargeError(AppError):
    status_code = 413
    detail = "File size exceeds maximum allowed"


class LLMError(AppError):
    status_code = 500
    detail = "LLM processing failed"


class InvalidJSONResponseError(AppError):
    status_code = 500
    detail = "LLM returned invalid JSON"


class ChunkingError(AppError):
    status_code = 500
    detail = "Failed to chunk document"
