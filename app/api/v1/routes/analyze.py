from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.pipeline import AnalysisPipeline
from app.schemas.report import RiskReport
from app.core.config import settings
from app.core.exceptions import (
    AppError,
    UnsupportedFileTypeError,
    FileTooLargeError,
    DocumentParsingError,
    LLMError
)
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.post("/analyze", response_model=RiskReport, status_code=200)
async def analyze_contract(
    file: UploadFile = File(...)
) -> RiskReport:
    logger.info("analyze_request_received", filename=file.filename, content_type=file.content_type)

    if file.content_type not in settings.allowed_file_types_list:
        raise UnsupportedFileTypeError(
            f"File type {file.content_type} not supported. Allowed types: PDF, DOCX"
        )

    file_content = await file.read()

    if len(file_content) > settings.max_file_size_bytes:
        raise FileTooLargeError(
            f"File size {len(file_content)} bytes exceeds maximum {settings.max_file_size_bytes} bytes"
        )

    try:
        pipeline = AnalysisPipeline()
        report = await pipeline.analyze_document(
            file_content=file_content,
            content_type=file.content_type,
            filename=file.filename
        )

        logger.info(
            "analyze_request_completed",
            filename=file.filename,
            risk_level=report.overall_risk_level
        )

        return report

    except (UnsupportedFileTypeError, FileTooLargeError, DocumentParsingError, LLMError):
        raise
    except AppError as e:
        logger.error("app_error", error=str(e), status_code=e.status_code)
        raise HTTPException(status_code=e.status_code, detail=e.detail)
    except Exception as e:
        logger.error("unexpected_error", error=str(e))
        raise HTTPException(status_code=500, detail="Internal server error")
