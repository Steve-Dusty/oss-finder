from pydantic_ai import Agent
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import shutil
from datetime import datetime
import json
from typing import Optional
import sys
import importlib.util
from dotenv import load_dotenv
from pydantic import BaseModel


from pydantic_ai import Agent
from pydantic_ai.models.google import GoogleModel

# Load environment variables
load_dotenv()

model = GoogleModel('gemini-2.5-flash')
agent = Agent(model, instructions='You are a research assistant helping users discover relevant open source repositories based on their research papers. Be helpful and concise.')
app = agent.to_ag_ui()

# If you want the server to run on invocation, you can do the following:
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="localhost", port=8000)