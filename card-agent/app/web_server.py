import os
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List
from dotenv import load_dotenv

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from google import genai
from google.genai import types
from mcp_client import ADCBMCPClient
from agent import run_agent_turn

load_dotenv()
mcp_client = ADCBMCPClient()
client = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global client
    # Startup: load env, connect to MCP server
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Warning: GEMINI_API_KEY environment variable is not set.")
    client = genai.Client(api_key=api_key)
    
    print("Connecting to FastMCP Server subprocess...")
    await mcp_client.connect()
    yield
    # Shutdown: disconnect MCP server
    print("Disconnecting MCP Server subprocess...")
    await mcp_client.disconnect()

app = FastAPI(title="ADCB Card Recommendation Agent UI", lifespan=lifespan)

class Message(BaseModel):
    role: str  # "user" or "assistant"
    content: str

class ChatRequest(BaseModel):
    message: str
    history: List[Message] = []

@app.post("/api/chat")
async def chat_endpoint(req: ChatRequest):
    if not client:
        raise HTTPException(status_code=500, detail="Gemini client not initialized.")
    
    gemini_history = []
    for msg in req.history:
        role = "model" if msg.role == "assistant" else "user"
        gemini_history.append(
            types.Content(
                role=role,
                parts=[types.Part.from_text(text=msg.content)]
            )
        )
    
    try:
        response_text = await run_agent_turn(client, gemini_history, req.message, mcp_client)
        
        updated_history = []
        for msg in gemini_history:
            text_content = ""
            parts = msg.parts or []
            for part in parts:
                if part.text:
                    text_content += part.text
                elif part.function_call:
                    text_content += f" [System: Requesting tool {part.function_call.name}]"
                elif part.function_response:
                    result_summary = str(part.function_response.response.get("result", ""))
                    if len(result_summary) > 60:
                        result_summary = result_summary[:60] + "..."
                    text_content += f" [System: Tool output: {result_summary}]"
            
            role = "assistant" if msg.role == "model" else "user"
            updated_history.append({
                "role": role,
                "content": text_content
            })
            
        return {
            "response": response_text,
            "history": updated_history
        }
        
    except Exception as e:
        print(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

static_dir = os.path.join(current_dir, "static")
os.makedirs(static_dir, exist_ok=True)

@app.get("/", response_class=HTMLResponse)
async def get_index():
    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        with open(index_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="<h1>Chatbot UI Front-end files missing. Please write index.html to the static/ directory.</h1>")

app.mount("/", StaticFiles(directory=static_dir), name="static")

if __name__ == "__main__":
    import uvicorn
    import sys
    if sys.platform == 'win32':
        import asyncio
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    uvicorn.run(app, host="127.0.0.1", port=8000)
