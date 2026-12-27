import ollama
from chatbot.config import MODEL_NAME
from chatbot.logger import logger

def get_ai_response(messages, temperature=0.7):
    try:
        response = ollama.chat(
            model=MODEL_NAME,
            messages=messages,
            stream=True,
            options={
                "temperature": temperature
            }
        )

        assistant_message = ""

        for chunk in response:
            content = chunk["message"]["content"]
            print(content, end="", flush=True)
            assistant_message += content
        print()
        return assistant_message

    except ollama.ResponseError as e:
        logger.error("Ollama API error: %s", e)

    except Exception as e:
        logger.exception("Unexpected error while getting AI response")

    return None
