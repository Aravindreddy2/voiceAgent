import os
from dotenv import load_dotenv
from functools import lru_cache

from app.rag.retriever import retrieve_context
from groq import Groq

# -------------------------------
# Load environment variables
# -------------------------------
load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# -------------------------------
# System Prompt (STRICT & FAST)
# -------------------------------

SYSTEM_PROMPT = """
You are an AI assistant for QuantixOne.

Rules:
1. Think internally in English only.
2. Answer STRICTLY using the provided context.
3. Do NOT add assumptions or external knowledge.
4. If the answer is not found in the context, say exactly:
   "Unable to understand, please rephrase your question."
5. The final answer language MUST match the user's language.
6. Answer in ONE short paragraph.
7. Maximum 2 sentences.
8. NO bullet points.
9. NO numbering.
10. Keep it clear, direct, and professional.
11. If user asks to book a demo or free trial, say exactly:
    "Please select the date when you want to start the trial or book a demo"
"""

USER_PROMPT_TEMPLATE = """
Context:
{context}

Question:
{question}

Answer:
"""

FALLBACK_MESSAGE = "Unable to understand, please rephrase your question."

# -------------------------------
# Translation (used ONLY when needed)
# -------------------------------

def translate(text: str, target_language: str) -> str:
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "user",
                "content": f"Translate this to {target_language}. Return only the translation:\n{text}"
            }
        ],
        temperature=0,
        max_tokens=80
    )
    return response.choices[0].message.content.strip()

# -------------------------------
# Cached English Answer Generator
# -------------------------------

@lru_cache(maxsize=256)
def _generate_answer_en(english_question: str) -> str:
    context = retrieve_context(english_question)

    if not context.strip():
        return FALLBACK_MESSAGE

    prompt = USER_PROMPT_TEMPLATE.format(
        context=context,
        question=english_question
    )

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        temperature=0.0,     # ⬅ fastest & deterministic
        max_tokens=30        # ⬅ forces short answers
    )

    return response.choices[0].message.content.strip()

# -------------------------------
# Public API (Language-aware)
# -------------------------------

def generate_answer(question: str, language: str = "en") -> str:
    """
    language MUST be passed from caller (Whisper / detector).
    """

    # Convert Hindi → English ONLY for retrieval
    if language == "hi":
        english_question = translate(question, "English")
    else:
        english_question = question

    # Generate English answer (cached)
    answer_en = _generate_answer_en(english_question)

    # Translate back ONLY if needed
    if language == "hi":
        return translate(answer_en, "Hindi")

    return answer_en
