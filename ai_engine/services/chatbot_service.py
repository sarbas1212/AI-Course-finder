"""
Context-aware chatbot service with manual session management.
Uses student profile + chat history as context for LLM calls.
"""
import uuid
import time
import logging
from django.conf import settings
from django.db.models import Max
from .prompt_builder import PromptBuilder
from .sanitizer import InputSanitizer
from ai_engine.models import ChatHistory, AIRequestLog

logger = logging.getLogger('ai_engine')


class ChatbotService:
    """Context-aware chatbot that uses student profile + recent chat history."""

    MAX_CONTEXT_MESSAGES = 20
    MAX_MESSAGE_LENGTH = 500

    def __init__(self):
        self.prompt_builder = PromptBuilder()
        self.sanitizer = InputSanitizer()

    def start_new_session(self, user):
        """Create a new chat session and return the session_id."""
        session_id = uuid.uuid4()
        logger.info(f"New chat session {session_id} started for user {user.id}")
        return session_id

    def get_user_sessions(self, user):
        """Get all unique chat sessions for a user, most recent first."""
        sessions = (
            ChatHistory.objects.filter(user=user)
            .values('session_id')
            .annotate(last_activity=Max('created_at'))
            .order_by('-last_activity')
        )
        # Get first message of each session for display
        result = []
        for s in sessions:
            first_msg = ChatHistory.objects.filter(
                user=user, session_id=s['session_id'], role=ChatHistory.Role.USER
            ).first()
            result.append({
                'session_id': s['session_id'],
                'preview': first_msg.message[:80] if first_msg else 'New session',
                'created_at': first_msg.created_at if first_msg else None,
            })
        return result

    def get_response(self, user, user_message, session_id):
        """
        Process user message and return AI response.

        Args:
            user: CustomUser instance
            user_message: Raw user input
            session_id: UUID of the chat session

        Returns:
            str: AI response text
        """
        # Sanitize input
        sanitized = self.sanitizer.sanitize(user_message, max_length=self.MAX_MESSAGE_LENGTH)
        if not sanitized:
            return "I couldn't process your message. Please try rephrasing."

        # Store user message
        ChatHistory.objects.create(
            user=user,
            session_id=session_id,
            role=ChatHistory.Role.USER,
            message=sanitized,
        )

        # Build context messages
        messages = self._build_context_messages(user, session_id)

        # Call LLM
        response_text = self._call_llm(user, messages)

        # Store assistant response
        ChatHistory.objects.create(
            user=user,
            session_id=session_id,
            role=ChatHistory.Role.ASSISTANT,
            message=response_text,
        )

        return response_text

    def _build_context_messages(self, user, session_id):
        """Build the message array for OpenAI with system context + history."""
        # Build profile context
        profile = getattr(user, 'profile', None)
        profile_context = ""
        if profile:
            profile_context = self.prompt_builder.build_profile_context(profile)

        system_msg = self.prompt_builder.chatbot_system_instruction(profile_context)

        # Get recent history
        history = ChatHistory.objects.filter(
            user=user, session_id=session_id
        ).order_by('-created_at')[:self.MAX_CONTEXT_MESSAGES]

        messages = [{"role": "system", "content": system_msg}]

        for msg in reversed(list(history)):
            role = "user" if msg.role == ChatHistory.Role.USER else "assistant"
            messages.append({"role": role, "content": msg.message})

        return messages

    def _call_llm(self, user, messages):
        """Call OpenAI for chatbot response with logging."""
        start_time = time.time()
        log_entry = AIRequestLog(
            user=user,
            request_type='chatbot',
            prompt_sent=str(messages[-1]) if messages else '',
            model_used=settings.LLM_MODEL_NAME,
        )

        try:
            import openai
            client_kwargs = {
                "api_key": settings.OPENAI_API_KEY,
                "timeout": 20,
            }
            if getattr(settings, 'OPENAI_BASE_URL', None):
                client_kwargs["base_url"] = settings.OPENAI_BASE_URL

            client = openai.OpenAI(**client_kwargs)

            response = client.chat.completions.create(
                model=settings.LLM_MODEL_NAME,
                messages=messages,
                temperature=0.7,
                max_tokens=800,
            )

            content = response.choices[0].message.content
            latency = int((time.time() - start_time) * 1000)

            log_entry.raw_response = content[:5000]
            log_entry.status = AIRequestLog.Status.SUCCESS
            log_entry.latency_ms = latency
            log_entry.save()

            return content

        except Exception as e:
            latency = int((time.time() - start_time) * 1000)
            log_entry.status = AIRequestLog.Status.FAILED
            log_entry.error_message = str(e)[:500]
            log_entry.latency_ms = latency
            log_entry.save()
            logger.error(f"Chatbot LLM error for user {user.id}: {e}")
            return "I'm sorry, I'm having trouble responding right now. Please try again."

    def get_session_messages(self, user, session_id):
        """Get all messages for a specific session."""
        return ChatHistory.objects.filter(
            user=user, session_id=session_id
        ).order_by('created_at')
