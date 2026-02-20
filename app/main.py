from services.rag_services import WikivoyageRAG

def test_rag():
    rag = WikivoyageRAG()

    context = rag.get_relevant_context(
        city="Paris",
        query="history and museums"
    )

    print("\nTop Retrieved Chunks:\n")
    for chunk in context:
        print("-" * 50)
        print(chunk[:500])


if __name__ == "__main__":
    test_rag()
