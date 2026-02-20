from groq import Groq
from app.core.config import GROQ_API_KEY
import json
client= Groq(api_key=GROQ_API_KEY)

def analyze_code_with_groq(code:str, language:str):

    prompt = f"""
    You are a senior software engineer.

    Analyze the following {language} code:

    {code}

    Return ONLY valid JSON.

    Format:

    {{
    "bugs": [],
    "improvements": [],
    "time_complexity": "",
    "security_issues": [],
    "summary": "",
    "score": 1
    }}

    Rules:
    - Output must be valid JSON
    - No markdown
    - No explanation
    - No extra text
    """

    response=client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "user", "content": prompt}
        ],
    )
    content = response.choices[0].message.content
    try:
         
         result = json.loads(content)
         return result
    except:
         return {"raw_response": content}