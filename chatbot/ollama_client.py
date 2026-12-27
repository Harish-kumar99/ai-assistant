import ollama
from chatbot.config import MODEL_NAME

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
        print("Ollama error:", e)

    except Exception as e:
        print("Something went wrong:", e)

    return None
