from chat_model import ChatModel
import requests
def cli_client():
    llm_assistant_api_endpoint = "http://localhost:8000"
    user_id = None
    while True:
        if not user_id:
            user_id = input("Enter your user id: ")
            if not user_id:
                raise ValueError("User id is required")
            print(f"User {user_id}, Welcome to the LLM Assistant.How can I help you today?")
        user_input = input(f"{user_id}: ")
        if user_input.lower() == "quit":
            break
        response = requests.post(f"{llm_assistant_api_endpoint}/chat", json={"message": user_input, "user_id": user_id})
        print(f"Agent: {response.json()['response']}")
        print("--------------------------------")

if __name__ == "__main__":
    cli_client()