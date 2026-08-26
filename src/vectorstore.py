from pathlib import Path
import random 
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
PERSIST_DIR = str(Path(__file__).resolve().parent.parent / "chroma_db")

embedding_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

def build_vectorstore(chunks):
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        persist_directory=PERSIST_DIR
    )
    
    return vectorstore

def get_vectorstore():
    return Chroma(
        persist_directory=PERSIST_DIR,
        embedding_function=embedding_model
    )


# if __name__ == "__main__":
#     from ingest import load_documents, chunk_documents

#     documents = load_documents()
#     chunks = chunk_documents(documents)

#     print(f"Embedding and storing {len(chunks)} chunks... (this may take a minute)")
#     vectorstore = build_vectorstore(chunks)
#     print("Done. Vector store saved to:", PERSIST_DIR)   


# if __name__ == "__main__":
#     vectorstore = get_vectorstore()

#     query = "how does the stock spanner algorithm work"
#     results = vectorstore.similarity_search(query, k=3)

#     print(f"Top {len(results)} results for: '{query}'\n")
#     for i, doc in enumerate(results, 1):
#         print(f"--- Result {i} (source: {doc.metadata['source']}) ---")
#         print(doc.page_content)
#         print()

def get_random_chunk(source):
    vectorstore = get_vectorstore()
    results=vectorstore.get(where={"source": source})

    documents=results['documents']
    metadata=results['metadatas']

    if not documents:
        return None

    idx=random.randint(0, len(documents) - 1)
    return {"content": documents[idx], "metadata": metadata[idx]}

if __name__=="__main__":
    chunk=get_random_chunk("processors_lab")
    print("Random chunk from 'processors_lab':\n")
    print(chunk['content'])
    print("\nMetadata:",chunk["metadata"])


from langchain_core.documents import Document

def add_text_to_store(text, source):
    from src.ingest import chunk_documents
    doc = Document(page_content=text, metadata={"source": source})
    chunks = chunk_documents([doc])
    vectorstore = get_vectorstore()
    vectorstore.add_documents(chunks)
    return len(chunks)