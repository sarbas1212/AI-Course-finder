"""
Response parser and JSON validator for LLM outputs.
Uses jsonschema for strict validation.
"""
import json
import logging
from jsonschema import validate, ValidationError

logger = logging.getLogger('ai_engine')

CAREER_RESPONSE_SCHEMA = {
    "type": "object",
    "required": [
        "career_paths", "skill_gap_analysis", "recommended_skills",
        "certifications", "entrance_exams", "roadmap",
        "confidence_reasoning", "explainability"
    ],
    "properties": {
        "career_paths": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": ["name", "match_score", "description"],
                "properties": {
                    "name": {"type": "string"},
                    "match_score": {"type": "integer", "minimum": 1, "maximum": 100},
                    "description": {"type": "string"},
                }
            }
        },
        "skill_gap_analysis": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["skill", "current_level", "required_level", "priority"],
            }
        },
        "recommended_skills": {
            "type": "array",
            "items": {"type": "string"}
        },
        "certifications": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["name", "provider"],
            }
        },
        "entrance_exams": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["name", "relevance"],
            }
        },
        "roadmap": {
            "type": "array",
            "minItems": 1,
            "items": {
                "type": "object",
                "required": ["phase", "duration", "tasks"],
            }
        },
        "confidence_reasoning": {"type": "string", "minLength": 10},
        "explainability": {"type": "string", "minLength": 10},
    }
}


class ResponseParser:
    """Parse and validate LLM JSON output."""

    def parse_career_response(self, raw_response):
        """
        Parse and validate career recommendation JSON.

        Args:
            raw_response: Raw string from LLM

        Returns:
            tuple: (parsed_dict, error_string) — one is always None
        """
        try:
            cleaned = self._clean_response(raw_response)
            data = json.loads(cleaned)
            validate(instance=data, schema=CAREER_RESPONSE_SCHEMA)
            logger.info("LLM response parsed and validated successfully")
            return data, None

        except json.JSONDecodeError as e:
            error = f"JSON parse error: {str(e)}"
            logger.error(f"Response parse failed: {error}")
            return None, error

        except ValidationError as e:
            error = f"Schema validation error: {e.message}"
            logger.error(f"Response validation failed: {error}")
            return None, error

        except Exception as e:
            error = f"Unexpected parse error: {str(e)}"
            logger.error(f"Response parse exception: {error}")
            return None, error

    def _clean_response(self, raw):
        """Strip markdown code fences and whitespace from LLM output."""
        cleaned = raw.strip()

        # Remove ```json ... ``` wrapper
        if cleaned.startswith("```"):
            lines = cleaned.split("\n")
            # Remove first line (```json) and last line (```)
            if lines[-1].strip() == "```":
                lines = lines[1:-1]
            else:
                lines = lines[1:]
            cleaned = "\n".join(lines)

        return cleaned.strip()

    def extract_confidence_score(self, structured_response):
        """Extract a numeric confidence score from career paths."""
        career_paths = structured_response.get('career_paths', [])
        if career_paths:
            scores = [cp.get('match_score', 0) for cp in career_paths]
            return round(sum(scores) / len(scores), 1)
        return None
