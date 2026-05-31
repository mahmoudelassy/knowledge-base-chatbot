from fastapi import FastAPI, Body
from pydantic import BaseModel
from app.rag.engine import RAGEngine

app=FastAPI()

rag_engine=RAGEngine()

class QueryRequest(BaseModel):
    question: str

@app.post("/query")
def query(request: QueryRequest):
    """
    Return an LLM generated answer, grounded using the PDF content
    """
    try:
        answer=rag_engine.generate_answer(request.question)
        return {
            "question":request.question,
            "answer":answer
        }
    except Exception as e:
        return {
            "question":request.question,
            "answer":None,
            "error": str(e)
        }