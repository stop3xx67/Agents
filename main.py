from graph import app
from llm_client import create_llm_client
from prompts import INTENT_PROMPT
from schemas import IntentOutput


client = create_llm_client()

def classify_intent(message: str):
    structured_client = client.with_structured_output(IntentOutput)

    response = structured_client.invoke(
        INTENT_PROMPT.format(message=message)
    )

    return response.should_exit


def main():
    print("=== CloudDesk Agent ===")
    print("Type 'exit' to quit.\n")

    while True:
        goal = input("You: ").strip()

        if goal.lower() == 'exit' or classify_intent(goal):
            print("Goodbye!")
            break

        if not goal:
            continue

        try:
            result = app.invoke({"goal": goal})

            print(f"\nAgent: {result['final_answer']}")
            print(f"Stop reason: {result['stop_reason']}")
            print(f"Steps: {result['current_step']}\n")

        except Exception as e:
            print(f"\nError: {e}\n")


if __name__ == "__main__":
    main()