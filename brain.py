from ollama import chat

print("JARVIS brain starting...")

while True:

    user_input = input("\nYou: ")

    if user_input.lower() in ["exit", "quit", "bye"]:
        print("JARVIS: Goodbye, sir.")
        break

    response = chat(
        model="qwen3:4b",
        messages=[
            {
                "role": "system",
                "content": """
You are JARVIS, a sophisticated personal AI assistant.

You are calm, intelligent, concise and helpful.
Address the user as "sir" occasionally, but don't overuse it.

You are running locally on the user's Windows laptop.

For now, you are only answering questions.
Do not pretend that you have performed an action unless you actually have.
"""
            },
            {
                "role": "user",
                "content": user_input
            }
        ]
    )

    answer = response.message.content

    print("\nJARVIS:", answer)