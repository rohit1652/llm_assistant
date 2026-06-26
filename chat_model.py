import ollama
import traceback
import time
import inspect
from tools.calaculator import add,subtract,multiply,divide,power,get_weather
from langchain_core.prompts import PromptTemplate
class ChatModel:
    def __init__(self,host: str):
        self.llm_client = ollama.Client(host=host)
        self.sessions = {}
    
    def parse_requirements(self,document_text: str):
        try:
            model_name = "qwen2.5:7b-instruct"
            messages = [
                {"role":"system","content":"You are a helpful assistant that can parse document text and extract the requirements."},
                {"role":"user","content":f"Parse the following document text and extract the requirements: {document_text}"}
            ]
            response = self.llm_client.chat(model=model_name,messages=messages)
            return response.message.content
        except Exception as e:
            print(f"Error: {e}")
            return f"Error: {str(e)}"

    def chat(self,user_request: str,user_id: str):
        # model_name = "llama3.1:8b"

        tools = [
    {
        "type": "function",
        "function": {
            "name": "add",
            "description": "Add all numbers in the list together and return the sum (e.g., [5, 10, 3] returns 18)",
            "parameters": {
                "type": "object",
                "properties": {
                    "numbers": {
                        "type": "array",
                        "items": {"type": "number"},
                        "description": "List of numbers to add together"
                    }
                },
                "required": ["numbers"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "subtract",
            "description": "Negate all numbers and sum them (e.g., [5, 10] returns -15)",
            "parameters": {
                "type": "object",
                "properties": {
                    "numbers": {
                        "type": "array",
                        "items": {"type": "number"},
                        "description": "List of numbers to negate and sum"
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
            "description": "Multiply all numbers in the list together and return the product (e.g., [2, 3, 4] returns 24, [15, 10] returns 150)",
            "parameters": {
                "type": "object",
                "properties": {
                    "numbers": {
                        "type": "array",
                        "items": {"type": "number"},
                        "description": "List of numbers to multiply together"
                    }
                },
                "required": ["numbers"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "divide",
            "description": "Divide each number in the list by the divisor (e.g., numbers=[10, 20], divisor=2 returns [5.0, 10.0])",  # ← FIXED!
            "parameters": {
                "type": "object",
                "properties": {
                    "numbers": {
                        "type": "array",
                        "items": {"type": "number"},
                        "description": "List of numbers to be divided"
                    },
                    "divisor": {
                        "type": "number",
                        "description": "The number to divide each element by"
                    }
                },
                "required": ["numbers", "divisor"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "power",
            "description": "Raise each number in the list to the given exponent (e.g., numbers=[2, 3], exponent=2 returns [4, 9])",  # ← Also fix this
            "parameters": {
                "type": "object",
                "properties": {
                    "numbers": {
                        "type": "array",
                        "items": {"type": "number"},
                        "description": "List of numbers to raise to the power"
                    },
                    "exponent": {  # ← Changed from "base" to "exponent"
                        "type": "number",
                        "description": "The exponent to raise each number to"
                    }
                },
                "required": ["numbers", "exponent"]  # ← Changed here too
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the weather for a given city",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "The city to get the weather for"
                    }
                },
                "required": ["city"]
            }
        }
    }
]
        model_name = "qwen2.5:7b-instruct"
        try:
            session = self.get_session(user_id)
            self.add_conversation(user_id,"user",user_request)
            response = self.llm_client.chat(model=model_name,messages=session,tools=tools)
            if response.done_reason == "load":
                retry_interval = 60
                print(f"Model is loading, waiting for {retry_interval} seconds")
                time.sleep(retry_interval)
                response = self.llm_client.chat(model=model_name,messages=session)
            print(f"Model Response: {response}")
            message_to_parse = ''
            if response.message.tool_calls:
                for tool_call in response.message.tool_calls:
                    tool_name = tool_call.function.name
                    args = tool_call.function.arguments
                    result = self.execute_tool(tool_name,args)
                    message_to_parse += result
                self.add_conversation(user_id,"tool",message_to_parse)
                response = self.llm_client.chat(model=model_name,messages=session)
            self.add_conversation(user_id,"assistant",response.message.content)
            return response.message.content
        except Exception as e:
            print(f"Error: {e}")
            return f"Error: {str(e)},traceback: {traceback.format_exc()}"
    
    def add_conversation(self,user_id: str,role: str,message: str):
        if user_id not in self.sessions.keys():
            self.sessions[user_id] = []
        self.sessions[user_id].append({"role": role, "content": message})
    
    def get_session(self, user_id: str) -> list:
        """Get conversation history for a specific user"""
        if user_id not in self.sessions:
            return []
        return self.sessions[user_id]

    def get_all_sessions(self) -> dict:
        """Get all sessions (all users)"""
        return self.sessions

    def delete_session(self, user_id: str) -> bool:
        """Delete a user's session. Returns True if deleted, False if not found."""
        if user_id in self.sessions:
            del self.sessions[user_id]
            return True
        return False

    def delete_all_sessions(self) -> bool:
        """Delete all sessions. Returns True if deleted, False if not found."""
        self.sessions = {}
        return True

    def get_active_users(self) -> list:
        """Get list of all user IDs with active sessions"""
        return list(self.sessions.keys())
    
    def execute_tool(self, tool_name: str, args: dict) -> str:
        available_tools = {
            "add": add,
            "subtract": subtract,
            "multiply": multiply,
            "divide": divide,
            "power": power,
            "get_weather": get_weather
        }
        try:
            if tool_name not in available_tools:
                return f"Error: Unknown tool '{tool_name}'"
            func = available_tools[tool_name]
            # Filter args to only include parameters the function accepts
            valid_params = set(inspect.signature(func).parameters.keys())
            filtered_args = {k: v for k, v in args.items() if k in valid_params}
            result = func(**filtered_args)
            return f"Tool {tool_name} executed successfully with result: {result}"
        except Exception as e:
            return f"Error: {e},traceback: {traceback.format_exc()}"