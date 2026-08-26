import streamlit as st
from src.generate import answer_question
from src.vectorstore import add_text_to_store
from src.vectorstore import get_random_chunk
from src.generate import generate_question, evaluate_answer
import os
from pathlib import Path
from src.vectorstore import PERSIST_DIR, get_vectorstore

def needs_setup():
    if not Path(PERSIST_DIR).exists():
        return True
    try:
        vectorstore = get_vectorstore()
        count = vectorstore._collection.count()
        return count == 0
    except Exception:
        return True

if needs_setup():
    with st.spinner("Setting up knowledge base for the first time... this may take a minute."):
        from src.ingest import load_documents, chunk_documents
        from src.vectorstore import build_vectorstore

        documents = load_documents()
        chunks = chunk_documents(documents)
        build_vectorstore(chunks)
st.set_page_config(page_title="Placement RAG Assistant", page_icon="📚")
st.title("📚 Placement Prep Assistant")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

tab_chat, tab_add, tab_quiz = st.tabs(["💬 Chat", "➕ Add Notes", "🧠 Quiz Me"])

with tab_chat:
    question=st.chat_input("Ask something from your notes...")

    if question:
       answer,sources=answer_question(question)
       st.session_state.chat_history.append({"question": question, "answer": answer, "sources": sources})

    for entry in st.session_state.chat_history:
       with st.chat_message("user"):
            st.write(entry['question'])
       with st.chat_message("assistant"):
             st.write(entry['answer'])
             used_sources=sorted(set(doc.metadata["source"] for doc in entry['sources']))
             st.caption(f"Sources: {', '.join(used_sources)}")


with tab_add:
    st.subheader("Add new notes to your knowledge base")

    source_choice = st.selectbox("Which category does this belong to?",["dsa", "processors_lab", "computer_networks", "resume"])

    
    input_method = st.radio("How do you want to add notes?", ["Paste text", "Upload file"])

    if input_method == "Paste text":
        new_text = st.text_area("Paste your notes here", height=200)

        if st.button("Add to knowledge base"):
            if new_text.strip():
                num_chunks = add_text_to_store(new_text, source_choice)
                st.success(f"Added! Split into {num_chunks} chunk(s) and stored under '{source_choice}'.")
            else:
                st.warning("Please paste some text first.")

    else:
        uploaded_file = st.file_uploader("Upload a .txt, .md, or .pdf file", type=["txt", "md", "pdf"])

        if uploaded_file and st.button("Add to knowledge base"):
            import tempfile
            from pathlib import Path

            suffix = Path(uploaded_file.name).suffix
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
                tmp_file.write(uploaded_file.read())
                tmp_path = Path(tmp_file.name)

            if suffix == ".pdf":
                from langchain_community.document_loaders import PyPDFLoader
                loader = PyPDFLoader(str(tmp_path))
            else:
                from langchain_community.document_loaders import TextLoader
                loader = TextLoader(str(tmp_path), encoding="utf-8")

            docs = loader.load()
            full_text = "\n".join(doc.page_content for doc in docs)
            num_chunks = add_text_to_store(full_text, source_choice)
            st.success(f"Added '{uploaded_file.name}'! Split into {num_chunks} chunk(s) and stored under '{source_choice}'.")

            os.remove(tmp_path)

with tab_quiz:
    st.subheader("Quiz yourself based on your notes!")

    quiz_source=st.selectbox("Quiz me on:",["dsa", "processors_lab", "computer_networks", "resume"],key="quiz_source")

    if st.button("New Question"):
        chunk=get_random_chunk(quiz_source)
        if chunk is None:
            st.warning(f"No chunks found for source '{quiz_source}'. Please add notes first.")

        else:
            st.session_state.quiz_chunk=chunk["content"]
            st.session_state.quiz_question=generate_question(chunk["content"])
            st.session_state.quiz_feedback=None

    if "quiz_question" in st.session_state and st.session_state.quiz_question:
        st.write(f"**Question:** {st.session_state.quiz_question}")
        user_answer=st.text_area("Your answer:", key="quiz_answer_box")

        if st.button("Submit Answer"):
            feedback=evaluate_answer(st.session_state.quiz_chunk,st.session_state.quiz_question,user_answer)
            st.session_state.quiz_feedback=feedback

        if "quiz_feedback" in st.session_state and st.session_state.quiz_feedback:
            st.write("**Feedback:**")
            st.info(st.session_state.quiz_feedback)