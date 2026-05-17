import google.generativeai as genai
import json
from typing import Any
from app.core.config import settings
from app.core.exceptions import LLMError, InvalidJSONResponseError
from app.core.logging import get_logger

logger = get_logger(__name__)


class GeminiClient:
    def __init__(self):
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(
            model_name=settings.GEMINI_MODEL,
            generation_config={
                "temperature": 0.2,
                "top_p": 0.95,
                "top_k": 40,
                "max_output_tokens": 8192,
            }
        )
        self.timeout = settings.GEMINI_TIMEOUT
        self.max_retries = settings.GEMINI_MAX_RETRIES

    async def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        retry_count: int = 0
    ) -> dict[str, Any]:
        try:
            full_prompt = f"{system_prompt}\n\n{user_prompt}\n\nRemember: Output ONLY valid JSON. No markdown, no explanations, no null values for required fields."

            logger.info(
                "llm_request_started",
                model=settings.GEMINI_MODEL,
                prompt_length=len(full_prompt),
                retry_count=retry_count
            )

            response = self.model.generate_content(
                full_prompt,
                request_options={"timeout": self.timeout}
            )

            if not response.text:
                raise LLMError("Empty response from LLM")

            response_text = response.text.strip()

            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            response_text = response_text.strip()

            try:
                parsed_json = json.loads(response_text)
                logger.info(
                    "llm_request_completed",
                    response_length=len(response_text),
                    retry_count=retry_count
                )
                return parsed_json

            except json.JSONDecodeError as e:
                logger.error(
                    "json_parsing_failed",
                    error=str(e),
                    response_preview=response_text[:500],
                    retry_count=retry_count
                )

                if retry_count < self.max_retries:
                    logger.info("retrying_llm_request", retry_count=retry_count + 1)
                    return await self.generate_json(system_prompt, user_prompt, retry_count + 1)

                raise InvalidJSONResponseError(f"LLM returned invalid JSON after {retry_count + 1} attempts")

        except InvalidJSONResponseError:
            raise
        except Exception as e:
            logger.error("llm_request_failed", error=str(e), retry_count=retry_count)

            if retry_count < self.max_retries:
                logger.info("retrying_llm_request_after_error", retry_count=retry_count + 1)
                return await self.generate_json(system_prompt, user_prompt, retry_count + 1)

            raise LLMError(f"LLM request failed after {retry_count + 1} attempts: {str(e)}")

    def count_tokens(self, text: str) -> int:
        try:
            result = self.model.count_tokens(text)
            return result.total_tokens
        except Exception as e:
            logger.warning("token_counting_failed", error=str(e))
            return len(text) // 4
