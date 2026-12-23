# Chapter 11, week 2: loads faq.csv and searches it.
import csv

from langchain.tools import tool

from memory import chroma_client


def load_faq(path="faq.csv"):
    """Put every row of the FAQ file in the `faq` collection."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = [
            f"{row['question']}\n{row['answer']}"
            for row in csv.DictReader(f)
            if row.get("question") and row.get("answer")
        ]
    if not rows:
        raise SystemExit(f"{path} needs two columns, question and answer.")

    # start empty each time, so an old price can't come back
    chroma_client.get_or_create_collection("faq")
    chroma_client.delete_collection("faq")
    collection = chroma_client.create_collection(
        "faq", configuration={"hnsw": {"space": "cosine"}}
    )
    collection.add(
        documents=rows, ids=[f"faq_{n}" for n in range(len(rows))]
    )
    return collection


# runs at every start: edit faq.csv, restart, and the answers change
faq = load_faq()


@tool
def search_faq(question: str) -> str:
    """Search the company's FAQ. Use this before you answer
    any question about the company.

    Args:
        question: what the customer wants to know
    """
    found = faq.query(query_texts=[question], n_results=3)
    return "\n\n".join(found["documents"][0])


if __name__ == "__main__":
    print(f"Loaded {faq.count()} FAQ entries.")
    question = input("Search the FAQ for: ")
    print(search_faq.invoke({"question": question}))
