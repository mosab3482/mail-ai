from groq import Groq
from app.config import settings
import logging
import json

logger = logging.getLogger(__name__)

client = Groq(api_key=settings.GROQ_API_KEY)

CATEGORIES = ["Support Request", "Complaint", "General Inquiry", "Sales/Partnership", "Spam"]

COMPANY_KNOWLEDGE = """
=== ODATECH SOLUTIONS - OFFICIAL KNOWLEDGE BASE ===
Company Name: OdaTech Solutions (أودا تك للحلول)
Founded: 2018
Headquarters: Dubai Internet City, UAE (with regional offices in Riyadh, KSA)
CEO: Omar D. Al-Amin
Website: www.odatech-solutions.com
Customer Support Hours: 24/7/365

PRODUCTS & PRICING:
1. OdaCloud Server: High-performance business cloud hosting.
   - Basic Tier: $49/month (2 vCPU, 4GB RAM, 50GB NVMe)
   - Pro Tier: $149/month (8 vCPU, 16GB RAM, 250GB NVMe, Auto-scaling)
   - Enterprise Tier: $499/month (Dedicated resources, 99.999% SLA, 24/7 priority support)
2. OdaShield Security: Comprehensive cybersecurity suite.
   - Features: Next-Gen Firewall, AI Malware Scanning, Zero-Trust Architecture.
   - Price: $299/year per business license.
3. OdaMail Workspace: Secure, encrypted enterprise email hosting.
   - Price: $6/month per user inbox.
4. Custom API & App Development: Tailored software solutions.
   - Price: Starting at $5,000 depending on project scope.
5. Managed IT Services & Consultation:
   - Price: $99/hour or a flat $999/month retainer fee.

POLICIES & GUARANTEES:
- Refund Policy: 30-day no-questions-asked money-back guarantee for all Cloud and Email products.
- Payment Methods Accepted: Credit Cards (Visa/Mastercard), PayPal, Bank Transfer, and Crypto (USDC/USDT).
- Support SLA: 1-hour maximum response time for Pro and Enterprise users; 12-hour maximum for Basic users.

INSTRUCTIONS FOR AI:
- Use the above information to answer any specific questions from the customer.
- Answer accurately based ONLY on this knowledge base. Do not invent products or prices.
- If a customer asks for a discount or complains about price, you can offer a 10% welcome discount code: ODA10WELCOME.
===================================================
"""

SYSTEM_PROMPT_EN = f"""You are a professional customer service representative at OdaTech Solutions, 
a leading cloud solutions and technical support company. 
Always be helpful, polite, and professional. Sign off with the company signature.

{COMPANY_KNOWLEDGE}"""

SYSTEM_PROMPT_AR = f"""أنت ممثل خدمة عملاء محترف في شركة OdaTech Solutions، 
شركة رائدة في مجال حلول السحابة والدعم التقني.
كن دائماً مفيداً ولطيفاً ومهنياً. استخدم قاعدة المعرفة أدناه للإجابة بدقة. 
ترجم المصطلحات بأسلوب احترافي عند الرد بالعربية. اختتم بالتوقيع الرسمي للشركة.

{COMPANY_KNOWLEDGE}"""

def classify_email(subject: str, body: str, language: str) -> str:
    """Ask the AI to classify the email into one of the 5 categories."""
    try:
        prompt = f"""Classify this email into exactly one of these categories:
{', '.join(CATEGORIES)}

Subject: {subject}
Body: {body[:500]}

Reply with ONLY the category name, nothing else."""

        resp = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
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
            model="llama-3.3-70b-versatile",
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
