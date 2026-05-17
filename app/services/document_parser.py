import fitz
from docx import Document
from PIL import Image
import pytesseract
from pdf2image import convert_from_bytes
from io import BytesIO
from typing import BinaryIO
from app.core.exceptions import DocumentParsingError, UnsupportedFileTypeError
from app.core.logging import get_logger

logger = get_logger(__name__)


class DocumentParser:
    @staticmethod
    async def parse(file_content: bytes, content_type: str, filename: str) -> str:
        try:
            if content_type == "application/pdf":
                return await DocumentParser._parse_pdf(file_content, filename)
            elif content_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                return await DocumentParser._parse_docx(file_content, filename)
            else:
                raise UnsupportedFileTypeError(f"File type {content_type} not supported")
        except UnsupportedFileTypeError:
            raise
        except Exception as e:
            logger.error("document_parsing_failed", filename=filename, error=str(e))
            raise DocumentParsingError(f"Failed to parse {filename}: {str(e)}")

    @staticmethod
    async def _parse_pdf(content: bytes, filename: str) -> str:
        try:
            doc = fitz.open(stream=content, filetype="pdf")
            text_parts = []
            has_text = False

            for page_num in range(len(doc)):
                page = doc[page_num]
                page_text = page.get_text()

                if page_text.strip():
                    has_text = True
                    text_parts.append(page_text)

            doc.close()

            if has_text:
                full_text = "\n\n".join(text_parts)
                logger.info("pdf_parsed_with_text", filename=filename, pages=len(text_parts))
                return full_text
            else:
                logger.info("pdf_has_no_text_attempting_ocr", filename=filename)
                return await DocumentParser._parse_pdf_with_ocr(content, filename)

        except Exception as e:
            logger.error("pdf_parsing_failed", filename=filename, error=str(e))
            raise DocumentParsingError(f"PDF parsing failed: {str(e)}")

    @staticmethod
    async def _parse_pdf_with_ocr(content: bytes, filename: str) -> str:
        try:
            images = convert_from_bytes(content)
            text_parts = []

            for i, image in enumerate(images):
                page_text = pytesseract.image_to_string(image)
                if page_text.strip():
                    text_parts.append(page_text)

            if not text_parts:
                raise DocumentParsingError("OCR produced no text from scanned PDF")

            full_text = "\n\n".join(text_parts)
            logger.info("pdf_parsed_with_ocr", filename=filename, pages=len(text_parts))
            return full_text

        except Exception as e:
            logger.error("ocr_parsing_failed", filename=filename, error=str(e))
            raise DocumentParsingError(f"OCR parsing failed: {str(e)}")

    @staticmethod
    async def _parse_docx(content: bytes, filename: str) -> str:
        try:
            doc = Document(BytesIO(content))
            text_parts = []

            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_parts.append(paragraph.text)

            for table in doc.tables:
                for row in table.rows:
                    row_text = " | ".join(cell.text.strip() for cell in row.cells)
                    if row_text.strip():
                        text_parts.append(row_text)

            if not text_parts:
                raise DocumentParsingError("DOCX contains no extractable text")

            full_text = "\n\n".join(text_parts)
            logger.info("docx_parsed", filename=filename, paragraphs=len(text_parts))
            return full_text

        except Exception as e:
            logger.error("docx_parsing_failed", filename=filename, error=str(e))
            raise DocumentParsingError(f"DOCX parsing failed: {str(e)}")
