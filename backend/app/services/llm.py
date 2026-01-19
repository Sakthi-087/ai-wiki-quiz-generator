import os
import json
import time
import logging
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
if not API_KEY:
    raise RuntimeError("GROQ_API_KEY not found in environment")

client = Groq(api_key=API_KEY)

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


# -------------------------
# PROMPTS
# -------------------------

SYSTEM_PROMPT = """
You are an academic quiz generator.

STRICT RULES:
- Use ONLY the provided article content.
- DO NOT use outside knowledge.
- DO NOT infer, guess, or assume facts.
- If a fact is not explicitly stated, DO NOT ask about it.
- Avoid personal trivia or speculation.
- Focus on factual, educational questions.

OUTPUT RULES:
- Output VALID JSON only.
- No markdown.
- No extra text.
"""

USER_PROMPT_TEMPLATE = """
ARTICLE CONTENT:
{content}

TASK:
Generate 5 to 8 multiple-choice questions strictly based on the article.

Each question MUST include:
- question (string)
- options (array of exactly 4 strings)
- answer (must match one option exactly)
- difficulty ("easy" | "medium" | "hard")
- explanation (based ONLY on the article)

JSON FORMAT:
{{
  "quiz": [
    {{
      "question": "",
      "options": ["", "", "", ""],
      "answer": "",
      "difficulty": "",
      "explanation": ""
    }}
  ]
}}
"""


# -------------------------
# VALIDATION
# -------------------------

def _validate_quiz(quiz_data: dict):
    if "quiz" not in quiz_data or not isinstance(quiz_data["quiz"], list):
        raise ValueError("Invalid quiz structure: missing 'quiz' list")

    if not (5 <= len(quiz_data["quiz"]) <= 8):
        raise ValueError("Quiz must contain 5–8 questions")

    for idx, q in enumerate(quiz_data["quiz"], start=1):
        if "question" not in q or not q["question"]:
            raise ValueError(f"Question {idx}: missing question text")

        if len(q.get("options", [])) != 4:
            raise ValueError(f"Question {idx}: must have exactly 4 options")

        if q.get("answer") not in q.get("options", []):
            raise ValueError(f"Question {idx}: answer not in options")

        if q.get("difficulty") not in {"easy", "medium", "hard"}:
            raise ValueError(f"Question {idx}: invalid difficulty")

        if not q.get("explanation"):
            raise ValueError(f"Question {idx}: missing explanation")


# -------------------------
# MAIN FUNCTION
# -------------------------

def generate_quiz(content: str) -> dict:
    if not content or len(content.strip()) < 500:
        raise ValueError("Article content too short for quiz generation")

    user_prompt = USER_PROMPT_TEMPLATE.format(content=content)

    logger.info("Sending content to LLM for quiz generation")

    last_error = None

    for attempt in range(3):  # retry loop
        try:
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.15,
                timeout=60,
            )

            raw_text = response.choices[0].message.content.strip()

            # ---- JSON SAFETY ----
            try:
                quiz_data = json.loads(raw_text)
            except json.JSONDecodeError:
                logger.error("LLM returned invalid JSON")
                raise ValueError("LLM output was not valid JSON")

            # ---- STRUCTURE VALIDATION ----
            _validate_quiz(quiz_data)

            logger.info("Quiz generation successful")
            return quiz_data

        except Exception as e:
            last_error = e
            err_text = str(e).lower()

            if "rate_limit" in err_text or "429" in err_text:
                logger.warning("Rate limit hit. Retrying in 2s...")
                time.sleep(2)
                continue

            if attempt < 2:
                logger.warning(f"LLM failure (attempt {attempt + 1}/3): {e}")
                time.sleep(1)
                continue

            break

    logger.error("LLM generation failed after retries")
    raise RuntimeError(f"LLM generation failed: {last_error}")
