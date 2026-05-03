from groq import Groq
from app.config import settings
import logging
import json

logger = logging.getLogger(__name__)

client = Groq(api_key=settings.GROQ_API_KEY)

CATEGORIES = ["Support Request", "Complaint", "General Inquiry", "Sales/Partnership", "Spam"]

SYSTEM_PROMPT_EN = """You are a professional customer service representative at OdaTech Solutions, 
a leading cloud solutions and technical support company. 
Always be helpful, polite, and professional. Sign off with the company signature."""

SYSTEM_PROMPT_AR = """أنت ممثل خدمة عملاء محترف في شركة OdaTech Solutions، 
شركة رائدة في مجال حلول السحابة والدعم التقني.
كن دائماً مفيداً ولطيفاً ومهنياً. اختتم بالتوقيع الرسمي للشركة."""

def classify_email(subject: str, body: str, language: str) -> str:
    """Ask the AI to classify the email into one of the 5 categories."""
    try:
        prompt = f"""Classify this email into exactly one of these categories:
{', '.join(CATEGORIES)}

Subject: {subject}
Body: {body[:500]}

Reply with ONLY the category name, nothing else."""

        resp = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=20,
            temperature=0.1,
        )
        result = resp.choices[0].message.content.strip()

        # Match to valid category
        for cat in CATEGORIES:
            if cat.lower() in result.lower():
                return cat
        return "General Inquiry"

    except Exception as e:
        logger.error(f"Classification error: {e}")
        return "General Inquiry"


def generate_reply(subject: str, body: str, language: str) -> str:
    """Generate a professional reply email in the same language as the original."""
    signature = settings.COMPANY_SIGNATURE_AR if language == "ar" else settings.COMPANY_SIGNATURE_EN
    system = SYSTEM_PROMPT_AR if language == "ar" else SYSTEM_PROMPT_EN

    lang_note = "Respond in Arabic only." if language == "ar" else "Respond in English only."

    user_prompt = f"""Write a professional email reply to this customer email.
{lang_note}
End your reply with this signature:

{signature}

---
Original Email Subject: {subject}
Original Email Body:
{body[:1500]}
---

Write only the reply body, no extra commentary."""

    try:
        resp = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=800,
            temperature=0.7,
        )
        return resp.choices[0].message.content.strip()

    except Exception as e:
        logger.error(f"Reply generation error: {e}")
        if language == "ar":
            return f"شكراً لتواصلك مع OdaTech Solutions. سيتواصل معك فريقنا قريباً.\n\n{signature}"
        return f"Thank you for contacting OdaTech Solutions. Our team will get back to you shortly.\n\n{signature}"
