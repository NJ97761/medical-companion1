from groq import Groq
import os
import json
from dotenv import load_dotenv

load_dotenv()

# -------------------------------------------------------
# Create the Groq client
# Groq is a free AI API that runs Llama 3 — very fast
# -------------------------------------------------------
client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def generate_medication_schedule(medicines: list, conditions: list):
    """
    Send medicines and conditions to Groq AI (Llama 3).
    Returns a safe schedule + drug interaction warnings.
    """

    prompt = f"""
You are a medical AI assistant helping elderly patients manage their medications safely.

A patient has the following conditions: {', '.join(conditions)}
They take the following medicines: {', '.join(medicines)}

Your job:
1. Build a safe daily medication schedule (morning/afternoon/evening/night)
2. Check for drug interactions between all medicines
3. Explain your reasoning simply so an elderly patient understands

Respond ONLY with a valid JSON object in exactly this format, no extra text, no markdown, no backticks:
{{
  "schedule": [
    {{
      "medicine": "medicine name here",
      "time": "8:00 AM",
      "instruction": "simple instruction like Take with breakfast"
    }}
  ],
  "warnings": [
    {{
      "medicines_involved": ["medicine1", "medicine2"],
      "severity": "danger or caution or info",
      "reason": "simple explanation of the interaction",
      "action": "what the patient should do"
    }}
  ],
  "reasoning": "A simple 2-3 sentence explanation of why you scheduled medicines this way"
}}

Rules:
- severity must be exactly: danger, caution, or info
- If no interactions found, return empty warnings array: []
- Keep all instructions simple — patient is elderly
- Time format must be like: 8:00 AM, 1:00 PM, 9:00 PM
- Return ONLY the JSON, absolutely no markdown, no backticks, no extra text
"""

    # -------------------------------------------------------
    # CALL GROQ API
    # Very similar to OpenAI's API format
    # model: llama-3.3-70b-versatile is free and very capable
    # messages: list of conversation turns
    # role "user" = the human asking the question
    # -------------------------------------------------------
    chat_completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,  # lower = more consistent/predictable responses
        max_tokens=1000
    )

    # -------------------------------------------------------
    # PARSE THE RESPONSE
    # response text is inside choices[0].message.content
    # -------------------------------------------------------
    response_text = chat_completion.choices[0].message.content.strip()

    # Clean up any markdown backticks just in case
    if response_text.startswith("```json"):
        response_text = response_text[7:]
    if response_text.startswith("```"):
        response_text = response_text[3:]
    if response_text.endswith("```"):
        response_text = response_text[:-3]

    response_text = response_text.strip()

    # Parse JSON string into Python dictionary
    schedule_data = json.loads(response_text)

    return schedule_data