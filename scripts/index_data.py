"""Rebuild the database from data/knowledge.txt. Run it whenever the notes change."""

from app import clients, config, rag


def main() -> None:
    chunks = rag.split_chunks(config.KNOWLEDGE_FILE.read_text(encoding="utf-8"))

    store = clients.create_vector_store(reset=True)
    store.add_texts(
        texts=[f"title: none | text: {chunk}" for chunk in chunks],
        metadatas=[{"original": chunk} for chunk in chunks],
        ids=[str(i) for i in range(len(chunks))],
    )

    # cached answers are no longer valid
    r = clients.redis_client()
    for key in r.scan_iter("cache:*"):
        r.delete(key)

    print(f"Done: {len(chunks)} chunks saved, cache cleared.")


if __name__ == "__main__":
    main()
