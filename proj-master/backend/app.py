from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from terminal import Terminal
import uvicorn

app = FastAPI(title="AI-Driven Python Terminal API", version="1.0.0")

# Allow local dev UIs
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

terminal = Terminal()

class ExecuteIn(BaseModel):
    input: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/help")
def help_():
    return {"help": terminal.get_help()}

@app.get("/history")
def history():
    return {"history": terminal.history}

@app.get("/stats")
def stats():
    return terminal.get_stats()

@app.post("/execute")
def execute(payload: ExecuteIn):
    result = terminal.execute(payload.input)
    return result

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
