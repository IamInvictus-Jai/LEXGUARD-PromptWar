from typing import List
from app.core.config import settings
from app.core.exceptions import ChunkingError
from app.core.logging import get_logger
from app.utils.text_utils import find_clause_boundaries, clean_text

logger = get_logger(__name__)


class SmartChunker:
    def __init__(self, threshold: int | None = None):
        self.threshold = threshold or settings.safe_char_threshold

    def chunk(self, text: str) -> List[str]:
        cleaned_text = clean_text(text)

        if len(cleaned_text) <= self.threshold:
            logger.info("document_fits_in_single_chunk", length=len(cleaned_text))
            return [cleaned_text]

        logger.info(
            "document_requires_chunking",
            length=len(cleaned_text),
            threshold=self.threshold
        )

        try:
            return self._split_at_boundaries(cleaned_text)
        except Exception as e:
            logger.error("chunking_failed", error=str(e))
            raise ChunkingError(f"Failed to chunk document: {str(e)}")

    def _split_at_boundaries(self, text: str) -> List[str]:
        boundaries = find_clause_boundaries(text)

        if len(boundaries) <= 1:
            logger.warning("no_clause_boundaries_found_using_simple_split")
            return self._simple_split(text)

        chunks = []
        current_chunk = ""
        current_start_idx = 0

        for i in range(1, len(boundaries)):
            segment_start = boundaries[i - 1]
            segment_end = boundaries[i]
            segment = text[segment_start:segment_end]

            if len(current_chunk) + len(segment) > self.threshold:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = segment
            else:
                current_chunk += segment

        if current_chunk:
            chunks.append(current_chunk.strip())

        final_segment = text[boundaries[-1]:]
        if final_segment.strip():
            if len(chunks[-1]) + len(final_segment) <= self.threshold:
                chunks[-1] += final_segment
            else:
                chunks.append(final_segment.strip())

        logger.info("document_chunked", num_chunks=len(chunks))
        return chunks

    def _simple_split(self, text: str) -> List[str]:
        chunks = []
        current_pos = 0

        while current_pos < len(text):
            chunk_end = current_pos + self.threshold
            if chunk_end >= len(text):
                chunks.append(text[current_pos:].strip())
                break

            split_pos = text.rfind('\n\n', current_pos, chunk_end)
            if split_pos == -1 or split_pos <= current_pos:
                split_pos = text.rfind('\n', current_pos, chunk_end)
            if split_pos == -1 or split_pos <= current_pos:
                split_pos = text.rfind('. ', current_pos, chunk_end)
            if split_pos == -1 or split_pos <= current_pos:
                split_pos = chunk_end

            chunks.append(text[current_pos:split_pos].strip())
            current_pos = split_pos

        logger.info("simple_split_completed", num_chunks=len(chunks))
        return chunks
