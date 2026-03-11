import os
from dotenv import load_dotenv
from agent import Agent


def main():
    # Load the API key from the .env file
    load_dotenv()
    api_key = os.getenv("ANTHROPIC_API_KEY")

    if not api_key:
        print("Error: ANTHROPIC_API_KEY not found in .env file.")
        print("Create a .env file with: ANTHROPIC_API_KEY=your-key-here")
        return

    agent = Agent(api_key=api_key)

    print("CLI Agent — type a task in plain English. Press Ctrl+C to quit.\n")

    while True:
        try:
            task = input("Your task: ").strip()
            if not task:
                continue
            agent.run(task)
            # Reset conversation history between tasks
            agent.messages = []
            print()
        except KeyboardInterrupt:
            print("\nGoodbye.")
            break


if __name__ == "__main__":
    main()
