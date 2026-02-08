import os
import sys
from dotenv import load_dotenv
from google import genai


def run_genai(prompt: str) -> None:
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY is not set. Create a .env with GEMINI_API_KEY=<key>.")
        sys.exit(1)

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt,
    )
    print(response.text)
def main() -> None:
    # If a prompt is passed as command-line arguments
    if len(sys.argv) > 1:
        prompt = " ".join(sys.argv[1:])
    else:
        # Otherwise, ask the user for a prompt interactively.
        prompt = input("Enter your prompt for the AI agent: ")

    run_genai(prompt)


if __name__ == "__main__":
    main()
