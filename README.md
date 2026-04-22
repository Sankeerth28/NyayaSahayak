# Nyaya Sahayak - AI Legal Assistant

An AI-powered legal assistant for the Indian legal system using **Bharatiya Nyaya Sanhita (BNS) 2023**.

## Features

- **RAG-based Q&A**: Retrieves answers strictly from BNS 2023 provisions
- **Multilingual Support**: Hindi and English input
- **Zero Hallucination**: Falls back when context is insufficient
- **SGI Compliant**: Mandatory disclaimers on all responses
- **Citations**: Always cites BNS section numbers

## Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | FastAPI + Python 3.10 |
| AI Orchestration | LangGraph |
| Vector DB | Pinecone |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) |
| LLM | OpenAI GPT-4o-mini |
| Frontend | Streamlit |
| Translation | googletrans |
| Deployment | Docker + Render |

## Project Structure

```
nyaya-sahayak/
├── app/
│   ├── main.py           # FastAPI application
│   ├── rag_pipeline.py   # LangGraph RAG state machine
│   ├── retriever.py      # Pinecone vector retriever
│   ├── llm.py            # OpenAI LLM wrapper
│   ├── translator.py     # Hindi-English translation
│   ├── middleware.py     # SGI compliance middleware
│   └── prompt.py         # System prompts
├── data/
│   └── sample_bns.json   # BNS 2023 legal provisions
├── frontend/
│   └── streamlit_app.py  # Streamlit chat UI
├── requirements.txt
├── Dockerfile
├── .env.example
└── README.md
```

## Quick Start

### 1. Clone and Setup

```bash
git clone <your-repo-url>
cd nyaya-sahayak
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your API keys:

```env
OPENAI_API_KEY=sk-your-key-here
PINECONE_API_KEY=your-pinecone-key
PINECONE_ENVIRONMENT=us-west1-gcp
PINECONE_INDEX_NAME=nyaya-sahayak
```

### 3. Run Backend

```bash
uvicorn app.main:app --reload --port 10000
```

### 4. Run Frontend

```bash
streamlit run frontend/streamlit_app.py
```

## Docker Deployment

### Build

```bash
docker build -t nyaya-sahayak .
```

### Run

```bash
docker run -p 10000:10000 --env-file .env nyaya-sahayak
```

## Deployment Guide

### Render (Backend)

1. **Push to GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin <your-github-repo>
   git push -u origin main
   ```

2. **Create Render Service**
   - Go to https://render.com
   - Create new **Web Service**
   - Connect your GitHub repo
   - Configure:
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port 10000`
     - **Environment Variables**: Add all from `.env`

3. **Set Environment Variables**
   - `OPENAI_API_KEY`
   - `PINECONE_API_KEY`
   - `PINECONE_ENVIRONMENT`
   - `PINECONE_INDEX_NAME`

### Streamlit Cloud (Frontend)

1. Go to https://streamlit.io/cloud
2. Connect GitHub repo
3. Set main file path: `frontend/streamlit_app.py`
4. Add environment variable:
   - `API_URL`: Your Render backend URL (e.g., `https://nyaya-sahayak.onrender.com`)

### Uptime Monitoring (Optional)

Use a cron job to ping your Render backend:

```bash
# Add to crontab (runs every 5 minutes)
*/5 * * * * curl -s https://your-render-url.onrender.com/health > /dev/null
```

Or use services like:
- UptimeRobot (free tier)
- cron-job.org

## API Endpoints

### POST `/ask`

Main query endpoint.

**Request:**
```json
{
  "query": "What is the punishment for murder?",
  "language": "en"
}
```

**Response:**
```json
{
  "SGI_LABEL": "Synthetically Generated Information",
  "DISCLAIMER": "This AI-generated response is not legal advice. Consult a licensed lawyer.",
  "data": {
    "answer": "Under BNS Section 101...",
    "sources": [
      {"section": "Section 101", "chapter": "XIV"}
    ]
  }
}
```

### GET `/health`

Health check for monitoring.

## Testing

### Test Queries

1. **English**: "punishment for murder"
2. **Hindi**: "हत्या की सजा क्या है"
3. **Comparison**: "difference between murder and culpable homicide"
4. **Self-defence**: "right to private defence"

### Expected Behavior

- Correct BNS sections cited
- No IPC references
- Fallback response when context missing
- Disclaimer always present

## Compliance

Every response includes:
- `SGI_LABEL`: "Synthetically Generated Information"
- `DISCLAIMER`: Legal disclaimer
- Section citations

UI displays permanent red banner: **"AI-GENERATED ASSISTANCE - NOT LEGAL ADVICE"**

## Limitations

- Only covers BNS 2023 (not IPC, CrPC, or other laws)
- Requires internet for Pinecone/OpenAI
- Translation quality depends on googletrans

## Future Enhancements

- Bhashini integration for better Indian language support
- Local vector store option (FAISS)
- Multi-section cross-referencing
- Case law integration

## License

MIT License

## Disclaimer

This tool provides informational assistance only and does not constitute legal advice. Always consult a qualified advocate for legal matters.
