from fastapi import FastAPI
from pydantic import BaseModel
from typing import Optional

from app.rag_pipeline import run_rag
from app.translator import translate_input, detect_hindi
from app.middleware import sgi_middleware

app = FastAPI(
    title="Nyaya Sahayak",
    description="AI-powered Legal Assistant for Bharatiya Nyaya Sanhita (BNS) 2023",
    version="1.0.0"
)

# Register middleware
app.middleware("http")(sgi_middleware)


class QueryRequest(BaseModel):
    """Request schema for legal queries."""
    query: str
    language: Optional[str] = "en"


class QueryResponse(BaseModel):
    """Response schema for legal queries."""
    answer: str
    sources: list
    translated_from: Optional[str] = None


@app.get("/")
async def root():
    """Health check endpoint."""
    return {
        "service": "Nyaya Sahayak",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Health check for deployment monitoring."""
    return {"status": "healthy"}


@app.post("/ask", response_model=QueryResponse)
async def ask(request: QueryRequest):
    """
    Main endpoint for legal queries.

    Accepts query in any supported language, translates to English,
    retrieves relevant BNS sections, and generates answer.
    """
    # Detect if input is Hindi and translate
    original_language = request.language
    if request.language == "auto" or detect_hindi(request.query):
        original_language = "hi" if detect_hindi(request.query) else "en"

    # Translate query to English for retrieval
    translated_query = translate_input(request.query, original_language)

    # Run RAG pipeline
    result = run_rag(translated_query)

    # Build response
    response = QueryResponse(
        answer=result["answer"],
        sources=result["sources"],
        translated_from=original_language if original_language != "en" else None
    )

    return response


@app.post("/api/v1/query", response_model=QueryResponse)
async def api_query(request: QueryRequest):
    """
    Alternative API endpoint for programmatic access.

    Same functionality as /ask but with versioned path.
    """
    return await ask(request)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=10000)
