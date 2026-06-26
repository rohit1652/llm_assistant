# test_multiplication.py
import ollama

tools = [
    {
        "type": "function",
        "function": {
            "name": "add",
            "description": "Add numbers together and return the sum",
            "parameters": {
                "type": "object",
                "properties": {
                    "numbers": {
                        "type": "array",
                        "items": {"type": "number"},
                        "description": "List of numbers to add"
                    }
                },
                "required": ["numbers"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "multiply",
            "description": "Multiply numbers together and return the product",
            "parameters": {
                "type": "object",
                "properties": {
                    "numbers": {
                        "type": "array",
                        "items": {"type": "number"},
                        "description": "List of numbers to multiply"
                    }
                },
                "required": ["numbers"]
            }
        }
    }
]

client = ollama.Client(host="http://localhost:11434")

print("="*60)
print("TEST 1: Simple multiplication")
print("="*60)

response = client.chat(
    model="qwen2.5:7b-instruct",
    messages=[
        {"role": "user", "content": "What's the product of 15 and 3?"}
    ],
    tools=tools
)

print(f"Content: '{response.message.content}'")
print(f"Tool calls: {response.message.tool_calls}")

if response.message.tool_calls:
    print("\n✅ Tool called!")
    for tc in response.message.tool_calls:
        print(f"  Function: {tc.function.name}")
        print(f"  Arguments: {tc.function.arguments}")
else:
    print("\n⚠️ No tool called - LLM answered directly")

print("\n" + "="*60)
print("TEST 2: Sequential - Add then multiply")
print("="*60)

response2 = client.chat(
    model="qwen2.5:7b-instruct",
    messages=[
        {"role": "user", "content": "Add 5 and 10, then multiply the result by 3"}
    ],
    tools=tools
)

print(f"Content: '{response2.message.content}'")
print(f"Tool calls: {response2.message.tool_calls}")

if response2.message.tool_calls:
    print(f"\n✅ {len(response2.message.tool_calls)} tool(s) called!")
    for i, tc in enumerate(response2.message.tool_calls):
        print(f"\nTool {i+1}:")
        print(f"  Function: {tc.function.name}")
        print(f"  Arguments: {tc.function.arguments}")
        
        # Check for the "base" parameter issue
        if 'base' in tc.function.arguments:
            print(f"  ⚠️ WARNING: Found 'base' parameter!")
        if tc.function.name == 'multiply' and 'base' in tc.function.arguments:
            print(f"  🔴 BUG REPRODUCED: multiply called with 'base'!")
else:
    print("\n⚠️ No tools called")

print("="*60)