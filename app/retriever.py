from typing import List, Dict, Any
from langchain_core.documents import Document
from pinecone import Pinecone
from sentence_transformers import SentenceTransformer
import os
import json

from dotenv import load_dotenv
load_dotenv()

# Use a model that produces 1024-dimensional vectors to match the Pinecone index
EMBEDDING_MODEL = "BAAI/bge-large-en-v1.5"


class PineconeRetriever:
    """
    Pinecone-based retriever for BNS 2023 legal documents.
    Uses sentence-transformers for embeddings and Pinecone for vector search.
    """

    def __init__(self):
        self.pc = None
        self.index = None
        self.model = SentenceTransformer(EMBEDDING_MODEL)
        self._initialize_pinecone()

    def _initialize_pinecone(self):
        """Initialize Pinecone client and index."""
        api_key = os.getenv("PINECONE_API_KEY")
        environment = os.getenv("PINECONE_ENVIRONMENT", "us-west1-gcp")
        index_name = os.getenv("PINECONE_INDEX_NAME", "nyaya-sahayak")

        if not api_key:
            print("Warning: PINECONE_API_KEY not set. Using mock retriever.")
            return

        try:
            self.pc = Pinecone(api_key=api_key)
            self.index = self.pc.Index(index_name)
            print(f"Connected to Pinecone index: {index_name}")
        except Exception as e:
            print(f"Pinecone initialization error: {e}")
            self.index = None

    def embed_query(self, query: str) -> List[float]:
        """Generate embedding for a query."""
        embedding = self.model.encode(query, convert_to_numpy=True)
        return embedding.tolist()

    def retrieve(self, query: str, top_k: int = 3) -> List[Document]:
        """
        Retrieve top_k relevant BNS sections.

        Args:
            query: User's legal query
            top_k: Number of results to return

        Returns:
            List of Document objects with section text and metadata
        """
        if self.index is None:
            return self._mock_retrieve(query, top_k)

        try:
            query_embedding = self.embed_query(query)

            results = self.index.query(
                vector=query_embedding,
                top_k=top_k,
                include_metadata=True,
                include_values=False
            )

            documents = []
            for match in results.matches:
                metadata = match.metadata or {}
                doc = Document(
                    page_content=metadata.get("text", ""),
                    metadata={
                        "section": metadata.get("section", "Unknown"),
                        "chapter": metadata.get("chapter", ""),
                        "score": match.score
                    }
                )
                documents.append(doc)

            return documents

        except Exception as e:
            print(f"Retrieval error: {e}")
            return self._mock_retrieve(query, top_k)

    def _mock_retrieve(self, query: str, top_k: int) -> List[Document]:
        """Fallback mock retriever when Pinecone is not configured."""
        # Load from local JSON
        data_path = os.path.join(os.path.dirname(__file__), "..", "data", "sample_bns.json")

        try:
            with open(data_path, 'r', encoding='utf-8') as f:
                chunks = json.load(f)

            documents = []
            for chunk in chunks[:top_k]:
                doc = Document(
                    page_content=chunk.get("text", ""),
                    metadata={
                        "section": chunk.get("section", "Unknown"),
                        "chapter": chunk.get("chapter", "")
                    }
                )
                documents.append(doc)

            return documents

        except FileNotFoundError:
            return []

    def upsert_chunks(self, chunks: List[Dict[str, Any]]):
        """
        Ingest BNS chunks into Pinecone.

        Args:
            chunks: List of dicts with 'section', 'text', 'chapter' keys
        """
        if self.index is None:
            print("Pinecone not initialized. Cannot upsert.")
            return

        vectors = []
        for i, chunk in enumerate(chunks):
            embedding = self.model.encode(chunk["text"], convert_to_numpy=True).tolist()
            vectors.append({
                "id": f"bns-{chunk['section'].replace(' ', '-')}",
                "values": embedding,
                "metadata": {
                    "section": chunk["section"],
                    "text": chunk["text"],
                    "chapter": chunk.get("chapter", "")
                }
            })

        self.index.upsert(vectors=vectors)
        print(f"Upserted {len(vectors)} chunks to Pinecone.")


# Singleton instance
_retriever = None

def get_retriever() -> PineconeRetriever:
    """Get or create the Pinecone retriever singleton."""
    global _retriever
    if _retriever is None:
        _retriever = PineconeRetriever()
    return _retriever


def retrieve_docs(query: str, top_k: int = 3) -> List[Document]:
    """Convenience function to retrieve documents."""
    retriever = get_retriever()
    return retriever.retrieve(query, top_k)
