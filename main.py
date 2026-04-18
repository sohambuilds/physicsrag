from agent import ask


def main():
    print("Physics Study Buddy — interactive CLI")
    print("Type 'quit' to exit.\n")
    thread_id = "cli-session"
    while True:
        question = input("You: ").strip()
        if question.lower() in ("quit", "exit", "q"):
            break
        if not question:
            continue
        result = ask(question, thread_id)
        print(f"Bot: {result['answer']}\n")


if __name__ == "__main__":
    main()
