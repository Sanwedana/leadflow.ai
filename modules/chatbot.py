import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def get_ai_response(question):
    try:
        api_key = os.getenv("NVIDIA_API_KEY")
        if not api_key:
            return "NVIDIA_API_KEY is missing. Add it to your .env file and restart the app."

        client = OpenAI(
            api_key=api_key,
            base_url="https://integrate.api.nvidia.com/v1",
            timeout=100.0,
            max_retries=0,
        )

        response = client.chat.completions.create(
            model=os.getenv("NVIDIA_MODEL", "openai/gpt-oss-20b"),
            messages=[
                {
                    "role": "system",
                    "content": """
                    You are LeadFlow AI, a business assistant.
                    Answer business-related questions clearly.
                    Be professional and helpful.
                    Do not invent company information.
                    """
                },
                {
                    "role": "user",
                    "content": question
                }
            ]
        )

        return response.choices[0].message.content

    except Exception as error:
        print("AI Error:", error)
        return "Sorry, the AI assistant is temporarily unavailable."
