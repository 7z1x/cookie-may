"""Retrieval test: is the correct chunk returned?"""

from app import rag

# (question, text that must appear in the retrieved chunks)
CASES = [
    ("how much is the t-shirt", "Nightfall"),
    ("is the jacket available in M?", "Hoodie"),
    ("how do I contact the store", "Contact"),
    ("where can I ask the admin", "Contact"),
    ("how do I buy", "How to buy"),
    ("can I return it", "returns"),
    ("how much is the long sleeve one", "Hoodie"),
    ("can I get my money back", "returns"),
    ("hey I have a question", "Contact"),
    ("which one still has XL", "Nightfall"),
]


def main() -> None:
    for k in [1, 3]:
        correct = 0
        print(f"\n=== top-{k} ===")
        for question, expected in CASES:
            if expected in " ".join(rag.search(question, k)):
                correct += 1
            else:
                print("MISS:", question)
        print(f"Score: {correct} of {len(CASES)}")


if __name__ == "__main__":
    main()
