from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
from agent import chat
from config import DEFAULT_USER_ID

app = FastAPI()

# --- Request/Response models ---

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]

class ChatResponse(BaseModel):
    choices: list

# --- Endpoint ---



@app.post("/v1/chat/completions")
async def chat_completions(request: ChatRequest):
    
    # 1. Extract the latest user message
    user_message = next(
        (m.content for m in reversed(request.messages) if m.role == "user"),
        None
    )

    # 2. Call your agent
    answer = chat(query=user_message, user_id=DEFAULT_USER_ID)

    # 3. Return in OpenAI-compatible format
    return {
        "choices": [
            {
                "message": {
                    "role": "assistant",
                    "content": answer
                }
            }
        ]
    }

@app.get("/v1/models")
async def list_models():
    return {
        "data": [
            {"id": "drug-rag-agent", "object": "model"}
        ]
    }

# --- Run ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)