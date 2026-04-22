"""
BNS 2023 Ingestion Script

Loads legal provisions from JSON and upserts to Pinecone vector store.
Run this once to populate the vector database.

Usage:
    python -m app.ingest
"""

import json
import os
from dotenv import load_dotenv

from app.retriever import PineconeRetriever

load_dotenv()


def load_bns_chunks(filepath: str = "data/sample_bns.json") -> list:
    """Load BNS chunks from JSON file."""
    # Resolve path relative to project root
    if not os.path.isabs(filepath):
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        filepath = os.path.join(project_root, filepath)

    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def main():
    """Main ingestion function."""
    print("=" * 50)
    print("Nyaya Sahayak - BNS 2023 Ingestion")
    print("=" * 50)

    # Load chunks
    print("\nLoading BNS chunks...")
    try:
        chunks = load_bns_chunks()
        print(f"Loaded {len(chunks)} sections from BNS 2023")
    except FileNotFoundError as e:
        print(f"Error: Could not find BNS data file - {e}")
        return
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in BNS data file - {e}")
        return

    # Check Pinecone configuration
    api_key = os.getenv("PINECONE_API_KEY")
    index_name = os.getenv("PINECONE_INDEX_NAME", "nyayashayak-1")

    if not api_key:
        print("\nWarning: PINECONE_API_KEY not set in .env")
        print("Chunks will be validated but not uploaded.")
        print("\nTo configure Pinecone:")
        print("1. Sign up at https://pinecone.io")
        print("2. Create an index named 'nyayashayak-1'")
        print("3. Add your API key to .env")
        return

    # Initialize retriever
    print(f"\nConnecting to Pinecone index: {index_name}...")
    retriever = PineconeRetriever()

    if retriever.index is None:
        print("\nError: Could not connect to Pinecone")
        print("Check your PINECONE_API_KEY and PINECONE_INDEX_NAME")
        return

    # Upsert chunks
    print(f"\nUpserting {len(chunks)} chunks to Pinecone...")
    retriever.upsert_chunks(chunks)

    print("\n" + "=" * 50)
    print("Ingestion Complete!")
    print("=" * 50)
    print(f"\nIndexed sections: {len(chunks)}")
    print(f"Index name: {index_name}")
    print("\nYou can now query the system using:")
    print("  - API: POST http://localhost:10000/ask")
    print("  - Frontend: streamlit run frontend/streamlit_app.py")


if __name__ == "__main__":
    main()
