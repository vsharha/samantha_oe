<<<<<<< Updated upstream
from dotenv import load_dotenv
import os
from cerebras.cloud.sdk import Cerebras
load_dotenv()

def request_cerebras(system_prompt: str, user_text: str, temperature: float=0.0):
    client = Cerebras(
        api_key=os.environ.get("CEREBRAS_API_KEY")
    )
=======
from cerebras.cloud.sdk import Cerebras
import os
from dotenv import load_dotenv

from samantha_ai.ai.client import parse_ai_response

load_dotenv()

# Instantiate client once at module level to avoid re-creation in a loop
try:
    client = Cerebras(api_key=os.environ.get("CEREBRAS_API_KEY"))
except Exception as e:
    client = None
    print(f"Error: Failed to initialize Cerebras client. Please check your API key. Details: {e}")


def request_cerebras(system_prompt: str, user_text: str):
    """
    Sends a request to the Cerebras AI model using a shared client
    and returns the parsed JSON response.
    """
    if not client:
        raise ConnectionError("Cerebras client is not initialized or available.")
>>>>>>> Stashed changes

    response = client.chat.completions.create(
        messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_text},
        ],
<<<<<<< Updated upstream
        model='gpt-oss-120b',
        stream=False,
        max_completion_tokens=20000,
        temperature=temperature,
        top_p=0.8
    )

    return response.choices[0].message.content
=======
        model="gpt-oss-120b",
        stream=False,
        max_completion_tokens=20000,
        temperature=0.6,
        top_p=0.8
    )

    return parse_ai_response(response.choices[0].message.content)
>>>>>>> Stashed changes
