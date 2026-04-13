"""
Core AI service for career recommendations.
Handles LLM API calls, retry logic, timeout, logging, and versioned storage.
"""
import time
import logging
from django.conf import settings
from .prompt_builder import PromptBuilder
from .response_parser import ResponseParser
from .sanitizer import InputSanitizer
from ai_engine.models import AIRecommendation, AIRequestLog

logger = logging.getLogger('ai_engine')


class AICareerService:
    """Main service for generating AI career recommendations."""

    def __init__(self):
        self.prompt_builder = PromptBuilder()
        self.response_parser = ResponseParser()
        self.sanitizer = InputSanitizer()
        self.max_retries = getattr(settings, 'LLM_MAX_RETRIES', 2)
        self.timeout = getattr(settings, 'LLM_TIMEOUT_SECONDS', 30)

    def generate_recommendation(self, user):
        """
        Main entry point: generate a versioned AI career recommendation.

        Args:
            user: CustomUser instance

        Returns:
            tuple: (AIRecommendation or None, error_message or None)
        """
        # Check prerequisites
        profile = getattr(user, 'profile', None)
        if not profile:
            return None, "Please complete your profile before requesting recommendations."

        latest_result = user.aptitude_results.first()
        if not latest_result:
            return None, "No aptitude test results found. Please take the test first."

        # Build prompt
        prompt = self.prompt_builder.build_career_prompt(
            profile=profile,
            aptitude_result=latest_result,
        )

        # Call LLM with retry
        raw_response, log_entry = self._call_llm_with_retry(
            user=user,
            prompt=prompt,
            request_type='recommendation'
        )

        if raw_response is None:
            return None, (
                "Our AI service is temporarily unavailable. "
                "Your test scores are saved — please try again in a few minutes."
            )

        # Parse and validate JSON
        parsed, parse_error = self.response_parser.parse_career_response(raw_response)
        if parsed is None:
            # Log the invalid JSON
            if log_entry:
                log_entry.status = AIRequestLog.Status.INVALID_JSON
                log_entry.error_message = parse_error
                log_entry.save()
            logger.error(f"Invalid JSON from LLM for user {user.id}: {parse_error}")
            return None, "AI generated an invalid response. Please try again."

        # Store versioned recommendation
        confidence = self.response_parser.extract_confidence_score(parsed)
        recommendation = self._store_versioned_recommendation(
            user=user,
            raw_response=raw_response,
            structured_response=parsed,
            aptitude_result=latest_result,
            confidence_score=confidence,
        )

        logger.info(f"Recommendation v{recommendation.version} created for user {user.id}")
        return recommendation, None

    def _call_llm_with_retry(self, user, prompt, request_type):
        """
        Call OpenAI API with retry logic and comprehensive logging.

        Returns:
            tuple: (raw_response_str or None, last_log_entry)
        """
        last_log = None

        for attempt in range(self.max_retries + 1):
            start_time = time.time()
            log_entry = AIRequestLog(
                user=user,
                request_type=request_type,
                prompt_sent=prompt[:5000],  # Truncate for storage
                retry_count=attempt,
                model_used=settings.LLM_MODEL_NAME,
            )

            try:
                raw_response, usage = self._call_openai(prompt)
                latency = int((time.time() - start_time) * 1000)

                log_entry.raw_response = raw_response[:10000]  # Truncate
                log_entry.status = AIRequestLog.Status.SUCCESS
                log_entry.latency_ms = latency
                log_entry.save()

                return raw_response, log_entry

            except TimeoutError:
                latency = int((time.time() - start_time) * 1000)
                log_entry.status = AIRequestLog.Status.TIMEOUT
                log_entry.error_message = f"Timeout after {self.timeout}s"
                log_entry.latency_ms = latency
                log_entry.save()
                last_log = log_entry
                logger.warning(
                    f"LLM timeout: attempt {attempt + 1}/{self.max_retries + 1} "
                    f"for user {user.id}"
                )

            except Exception as e:
                latency = int((time.time() - start_time) * 1000)
                log_entry.status = AIRequestLog.Status.FAILED
                log_entry.error_message = str(e)[:1000]
                log_entry.latency_ms = latency
                log_entry.save()
                last_log = log_entry
                logger.error(
                    f"LLM error: attempt {attempt + 1}/{self.max_retries + 1} "
                    f"for user {user.id}: {e}"
                )

            # Brief pause before retry
            if attempt < self.max_retries:
                time.sleep(1 * (attempt + 1))  # Simple backoff

        return None, last_log

    def _call_openai(self, prompt):
        """
        Make the actual OpenAI API call.

        Returns:
            tuple: (response_content_str, usage_dict)
        """
        import openai

        client_kwargs = {
            "api_key": settings.OPENAI_API_KEY,
            "timeout": self.timeout,
        }
        if getattr(settings, 'OPENAI_BASE_URL', None):
            client_kwargs["base_url"] = settings.OPENAI_BASE_URL
        
        client = openai.OpenAI(**client_kwargs)

        response = client.chat.completions.create(
            model=settings.LLM_MODEL_NAME,
            messages=[
                {"role": "system", "content": self.prompt_builder.system_instruction()},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            response_format={"type": "json_object"},
        )

        content = response.choices[0].message.content
        usage = {
            'prompt_tokens': response.usage.prompt_tokens if response.usage else None,
            'completion_tokens': response.usage.completion_tokens if response.usage else None,
        }

        return content, usage

    def _store_versioned_recommendation(self, user, raw_response, structured_response,
                                         aptitude_result, confidence_score=None):
        """
        Deactivate old versions and create a new versioned recommendation.
        Never deletes old recommendations.
        """
        current_max = AIRecommendation.objects.filter(user=user).count()
        new_version = current_max + 1

        # Deactivate all previous active versions
        AIRecommendation.objects.filter(
            user=user, is_active=True
        ).update(is_active=False)

        recommendation = AIRecommendation.objects.create(
            user=user,
            version=new_version,
            is_active=True,
            aptitude_result=aptitude_result,
            raw_response=raw_response,
            structured_response=structured_response,
            confidence_score=confidence_score,
            model_used=settings.LLM_MODEL_NAME,
        )

        return recommendation
