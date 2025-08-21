from fastapi import FastAPI, UploadFile # pyright: ignore[reportMissingImports]
from fastapi.middleware.cors import CORSMiddleware # pyright: ignore[reportMissingImports]
import shutil
import uuid

from vector_store import create_faiss_vector_store
from rag_qa import build_conversational_chain

app = FastAPI()
sessions = {}  # session_id -> QA chain

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/upload")
async def upload_file(file: UploadFile):
    # Save file locally
    with open(file.filename, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Create vector store
    create_faiss_vector_store(file.filename)

    # Create QA chain and store with session ID
    session_id = str(uuid.uuid4())
    sessions[session_id] = build_conversational_chain()

    return {"message": "PDF processed and indexed.", "session_id": session_id}


from pydantic import BaseModel

class QuestionRequest(BaseModel):
    session_id: str
    question: str

@app.post("/ask")
async def ask_question(request: QuestionRequest):
    qa = sessions.get(request.session_id)
    if not qa:
        return {"answer": "Invalid session ID or no document loaded."}
    try:
        answer = qa.run(request.question)
        return {"answer": answer}
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"error": str(e)}