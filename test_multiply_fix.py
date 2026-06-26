# test_just_multiply.py
import ollama

tools = [
    {
        "type": "function",
        "function": {
            "name": "multiply",
            "description": "Multiply numbers together",
            "parameters": {
                "type": "object",
                "properties": {
                    "numbers": {"type": "array", "items": {"type": "number"}}
                },
                "required": ["numbers"]
            }
        }
    }
]

client = ollama.Client(host="http://localhost:11434")

print("="*60)
print("TEST: Just multiply 56 with 56")
print("="*60)

response = client.chat(
    model="qwen2.5:7b-instruct",
    messages=[
        {"role": "user", "content": "Multiply 56 with 56 using the multiply function"}
    ],
    tools=tools
)

print(f"Tool calls: {response.message.tool_calls}")

if response.message.tool_calls:
    tc = response.message.tool_calls[0]
    print(f"✅ Called: {tc.function.name}({tc.function.arguments})")
else:
    print(f"❌ No tool called: {response.message.content}")

print("="*60)