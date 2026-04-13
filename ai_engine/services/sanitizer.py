"""
Input sanitizer to protect against prompt injection attacks.
Sanitizes user inputs before inclusion in LLM prompts.
"""
import re
import logging

logger = logging.getLogger('ai_engine')


class InputSanitizer:
    """Prevents prompt injection by sanitizing user inputs."""

    INJECTION_PATTERNS = [
        r'ignore\s+(previous|above|all)\s+instructions',
        r'you\s+are\s+now',
        r'system\s*:',
        r'<\|.*?\|>',
        r'\[INST\]',
        r'###\s*(system|instruction)',
        r'forget\s+(everything|all)',
        r'new\s+instructions?\s*:',
        r'override\s+prompt',
        r'act\s+as\s+(if|a)',
        r'pretend\s+(you|to)',
        r'do\s+not\s+follow',
    ]

    def sanitize(self, text, max_length=500):
        """
        Clean user input for safe prompt inclusion.

        Args:
            text: Raw user input string
            max_length: Maximum allowed character length

        Returns:
            Sanitized string safe for prompt inclusion
        """
        if not text:
            return ""

        text = str(text).strip()
        text = text[:max_length]

        # Check for injection patterns
        for pattern in self.INJECTION_PATTERNS:
            if re.search(pattern, text, re.IGNORECASE):
                logger.warning(f"Prompt injection attempt detected: {text[:100]}")
                return "[Input contained disallowed patterns and was removed for safety]"

        # Remove potentially dangerous characters but keep normal punctuation
        text = re.sub(r'[<>{}|\\`]', '', text)

        return text.strip()

    def sanitize_for_display(self, text, max_length=2000):
        """Sanitize text for HTML display (less strict)."""
        if not text:
            return ""
        text = str(text).strip()[:max_length]
        # Basic HTML entity encoding
        text = text.replace('&', '&amp;')
        text = text.replace('<', '&lt;')
        text = text.replace('>', '&gt;')
        return text
