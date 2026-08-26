from pathlib import Path
from langchain_community.document_loaders import TextLoader, PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SOURCES = ["dsa", "computer_networks", "processors_lab", "resume"]

def load_documents():
    all_docs = []

    for source in SOURCES:
        folder = DATA_DIR / source
        if not folder.exists():
            continue

        for file_path in folder.iterdir():
            if file_path.suffix == ".md":
                loader = TextLoader(str(file_path), encoding="utf-8")
            elif file_path.suffix == ".pdf":
                loader = PyPDFLoader(str(file_path))
            else:
                continue  

            docs = loader.load()

            for doc in docs:
                doc.metadata["source"] = source  

            all_docs.extend(docs)

    return all_docs



def chunk_documents(documents, chunk_size=500, chunk_overlap=50):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
      
    )

    return text_splitter.split_documents(documents)
if __name__ == "__main__":
    documents = load_documents()
    print(f"Loaded {len(documents)} documents")
    from collections import Counter
    counts = Counter(doc.metadata["source"] for doc in documents)
    print("Breakdown by source:", dict(counts))
    chunks=chunk_documents(documents)
    print(f"\nChunked into {len(chunks)} chunks")
    print("\nExample chunks:")
    print(chunks[5].page_content)
    print("Metadata:",chunks[5].metadata)
    for doc in documents[:3]:
        print("---")
        print("Source:", doc.metadata["source"])
        print("Preview:", doc.page_content[:200])


if __name__ == "__main__":
    documents = load_documents()
    print(f"Loaded {len(documents)} documents")

    from collections import Counter
    counts = Counter(doc.metadata["source"] for doc in documents)
    print("Breakdown by source:", dict(counts))