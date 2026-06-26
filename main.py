from chat_model import ChatModel
from data_models import ChatRequest
from rag_module.doc_parser import WordDocumentParser

from fastapi import FastAPI,Response,Request
app = FastAPI()
llm_api_endpoint = "http://localhost:11434"
chat_model = ChatModel(host=llm_api_endpoint)

@app.get("/requirements")
async def parse_requirements(document_name: str):
    document_text = WordDocumentParser(document_name=document_name).parse_document()
    requirements = chat_model.parse_requirements(document_text)
    return {"requirements": requirements}

@app.post("/chat")
async def chat(request: ChatRequest):
    response = chat_model.chat(user_request=request.message,user_id=request.user_id)
    return {"response": response}

@app.get("/health")
async def health():
    return {"status": "Alive"}

@app.get("/sessions")
async def sessions():
    active_sessions = chat_model.get_all_sessions()
    return {"sessions": active_sessions}

@app.delete("/sessions")
async def delete_all_sessions():
    chat_model.delete_all_sessions()
    return {"status": "All sessions deleted successfully"}

@app.get("/sessions/{user_id}")
async def get_session(user_id: str):
    active_session = chat_model.get_session(user_id)
    return {"session": active_session}

@app.delete("/session/{user_id}")
async def delete_session(user_id: str):
    chat_model.delete_session(user_id)
    return {"status": f"{user_id}'s session deleted successfully"}