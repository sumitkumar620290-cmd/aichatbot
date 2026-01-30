from openai import OpenAI
import os
from dotenv import load_dotenv
import sys

# Load environment variables
load_dotenv()
api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    print("Error: OPENROUTER_API_KEY not found in .env file.")
    sys.exit(1)

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key,
)

def main():
    print("--------------------------------------------------")
    print("OpenRouter CLI Chat")
    print("Type 'exit' or 'quit' to end the conversation.")
    print("--------------------------------------------------")

    history = []

    while True:
        try:
            user_input = input("\nYou: ")
            if user_input.lower() in ['exit', 'quit']:
                print("Exiting chat...")
                break
            
            if not user_input.strip():
                continue

            history.append({"role": "user", "content": user_input})

            completion = client.chat.completions.create(
                model="openai/gpt-3.5-turbo", # You can change the model here
                messages=history
            )

            reply = completion.choices[0].message.content
            print(f"AI: {reply}")
            
            history.append({"role": "assistant", "content": reply})
            
        except KeyboardInterrupt:
            print("\nExiting chat...")
            break
        except Exception as e:
            print(f"\nAn error occurred: {e}")

if __name__ == "__main__":
    main()
