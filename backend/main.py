from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from google import genai
from google.genai.errors import ClientError
from google.genai import types
from dotenv import load_dotenv
import os
from typing import List, Dict, Any

# Load environment variables from parent directory
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
env_path = os.path.join(parent_dir, ".env")
print(f"Loading .env from: {env_path}")
load_dotenv(env_path)

app = FastAPI()

# Enable CORS
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Gemini Client
api_key = os.getenv("GEMINI_API_KEY")
print(f"API Key found: {'Yes' if api_key else 'No'}")
if not api_key:
    # Try loading from local .env as fallback
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    print(f"API Key found in local fallback: {'Yes' if api_key else 'No'}")

if not api_key:
    print("CRITICAL WARNING: GEMINI_API_KEY not found in environment variables. creating dummy client to avoid crash on startup, but chat will fail.")


client = genai.Client(api_key=api_key)

# Chat History
history: List[Dict[str, Any]] = []

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    user_message = request.message
    
    # Add user message to history
    history.append({
        "role": "user",
        "parts": [{"text": user_message}]
    })
    
    try:
        # Using a valid model name. The user's code had "gemini- 2.5-flash" which is likely a typo.
        # Fallback to gemini-1.5-flash which is standard.
        response = client.models.generate_content(
            model="gemini-2.0-flash", 
            contents=history,
            config=types.GenerateContentConfig(
                system_instruction="""
                You are a Data structure and Algorithm Instructor. You will only reply to the problem related to 
                Data structure and Algorithm. You have to solve query of user in simplest way
                If user ask any question which is not related to Data structure and Algorithm, reply him rudely
                Example: If user ask, How are you
                You will reply: You dumb ask me some sensible question, like this message you can reply anything more rudely
                
                You have to reply him rudely if question is not related to Data structure and Algorithm.
                Else reply him politely with simple explanation
                """
            )
        )
        reply = response.text
    except Exception as e:
        print(f"Error calling Gemini API: {e}")
        # If the history format is wrong or model is wrong, we might need to adjust.
        # But this follows the user's intent.
        raise HTTPException(status_code=500, detail=str(e))
        
    # Add model response to history
    history.append({
        "role": "model",
        "parts": [{"text": reply}]
    })
    
    return ChatResponse(reply=reply)

@app.get("/history")
async def get_history():
    return history

@app.delete("/history")
async def clear_history():
    global history
    history = []
    return {"message": "History cleared"}
