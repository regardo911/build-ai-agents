# Chapter 7: saves each report and finds related old ones.
from datetime import datetime

import chromadb

# This creates a local database in the ./chroma_data folder
chroma_client = chromadb.PersistentClient(path="./chroma_data")
memory = chroma_client.get_or_create_collection(
    name="research_memory",
    configuration={"hnsw": {"space": "cosine"}},
)

# Lower = stricter. 0 is an exact match, 1 is unrelated.
MAX_DISTANCE = 0.7


def save_to_memory(topic, report, client_id="me"):
    """Save a research report to long-term memory."""
    now = datetime.now()
    memory.add(
        documents=[f"Topic: {topic}\n\n{report}"],
        metadatas=[{
            "topic": topic,
            "date": f"{now:%Y-%m-%d}",
            "client_id": client_id,
        }],
        ids=[f"research_{now:%Y%m%d_%H%M%S_%f}"],
    )


def recall_memory(topic, n_results=3, client_id="me"):
    """Search memory for relevant past research."""
    results = memory.query(
        query_texts=[topic],
        n_results=n_results,
        where={"client_id": client_id},
    )
    matches = zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    )
    kept = [
        f"[Saved {meta['date']}]\n{doc}"
        for doc, meta, distance in matches
        if distance <= MAX_DISTANCE
    ]
    return "\n\n".join(kept) or None
