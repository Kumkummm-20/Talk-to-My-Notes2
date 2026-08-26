# 📚 Talk to My Notes — Personal Placement Prep RAG Assistant

A Retrieval-Augmented Generation (RAG) application that turns your own study notes into an interactive chatbot and study tool — built with LangChain, ChromaDB, and Groq.

**[Live Demo →](https://talk-to-my-notes.streamlit.app)** *(update with your actual deployed URL)*

---

## What it does

Instead of answering from general internet knowledge, this assistant answers **only from notes you provide** — DSA/LeetCode solutions, coursework notes, resume content, or anything else you feed it. It has three modes:

- **💬 Chat** — ask questions, get answers grounded in your actual notes, with source citations
- **➕ Add Notes** — paste text or upload a `.txt` / `.md` / `.pdf` file at any time; it's chunked, embedded, and added to the knowledge base immediately — no restart or rebuild needed
- **🧠 Quiz Me** — pick a topic, get a question generated from your notes, type an answer, and receive grounded, specific feedback (correct / partially correct / incorrect)

The system is explicitly designed to **say "I don't know" rather than hallucinate** when a question falls outside what's in your notes — verified directly in the evaluation below.

---

## Why I built this

Most student RAG projects are a generic "chat with a PDF" demo. This one is built around a real, personal use case — placement/interview prep — using my own DSA notes, coursework, and resume as the corpus, with a genuine evaluation harness measuring how well it actually performs rather than just showing that it runs.

---

## Architecture

```
                     ┌─────────────────────┐
                     │   Your Notes         │
                     │  (.md, .pdf files)    │
                     └──────────┬───────────┘
                                │
                    ┌───────────▼────────────┐
                    │   Ingestion (ingest.py)  │
                    │  Load → Chunk (500 chars, │
                    │   50 overlap)             │
                    └───────────┬────────────┘
                                │
                    ┌───────────▼────────────┐
                    │   Embeddings              │
                    │  sentence-transformers    │
                    │  (all-MiniLM-L6-v2, local) │
                    └───────────┬────────────┘
                                │
                    ┌───────────▼────────────┐
                    │   ChromaDB (vector store) │
                    │   persisted to disk,      │
                    │   supports live add/update │
                    └───────────┬────────────┘
                                │
              ┌─────────────────┼─────────────────┐
              │                 │                 │
    ┌─────────▼──────┐ ┌────────▼───────┐ ┌───────▼────────┐
    │  Similarity      │ │  Random chunk    │ │  Add new text/   │
    │  search (Chat)    │ │  by source       │ │  file (dynamic    │
    │                   │ │  (Quiz Me)       │ │  ingestion)        │
    └─────────┬──────┘ └────────┬───────┘ └───────┬────────┘
              │                 │                 │
              └─────────────────┼─────────────────┘
                                │
                    ┌───────────▼────────────┐
                    │   Groq LLM (openai/gpt-  │
                    │   oss-20b) — grounded     │
                    │   generation, question     │
                    │   generation, answer eval  │
                    └───────────┬────────────┘
                                │
                    ┌───────────▼────────────┐
                    │   Streamlit UI             │
                    │   (Chat / Add Notes / Quiz) │
                    └────────────────────────┘
```

---

## Tech stack

| Component | Choice | Why |
|---|---|---|
| Orchestration | LangChain | Standard tooling for chaining retrieval + generation steps |
| Embeddings | `sentence-transformers` (`all-MiniLM-L6-v2`) | Free, runs locally on CPU, no API cost for embedding |
| Vector store | ChromaDB | Native metadata filtering + easy incremental `add_documents()`, needed for live "add notes anytime" |
| LLM | Groq (`openai/gpt-oss-20b`) | Free tier, very low latency, no local GPU required |
| PDF parsing | `pypdf` | Simple, reliable text extraction |
| UI | Streamlit | Fast to build a real interactive app without frontend code |
| Deployment | Streamlit Community Cloud | Free hosting, GitHub-integrated |

---

## Evaluation

A custom 16-question evaluation set was built directly from the corpus (DSA, Processors Lab, Computer Networks notes), including deliberately hard reasoning questions and out-of-corpus "trick" questions to test hallucination resistance.

| Metric | Result |
|---|---|
| **Retrieval accuracy** (correct source in top-3) | **100%** (14/14 scorable questions) |
| **Answer quality** (LLM-as-judge, 1–5 scale) | **4.9 / 5** average |
| **Hallucination resistance** (2 out-of-corpus trick questions) | **5/5 both** — correctly declined to answer rather than inventing a response |

Methodology: retrieval accuracy checks whether the expected source appears anywhere in the top-3 similarity search results. Answer quality is scored by a second LLM call comparing the generated answer against a hand-written expected answer. Full eval set and scoring logic: [`src/evaluate.py`](src/evaluate.py).

---

## Project structure

```
├── data/                  # Source notes, organized by topic
│   ├── dsa/
│   ├── computer_networks/
│   ├── processors_lab/
│   └── resume/
├── src/
│   ├── ingest.py          # Document loading + chunking
│   ├── vectorstore.py     # Embeddings + ChromaDB (build, query, add, random-fetch)
│   ├── generate.py        # Answer generation, quiz question generation, answer evaluation
│   └── evaluate.py        # Evaluation harness (retrieval + answer quality)
├── app.py                 # Streamlit application (3 tabs: Chat, Add Notes, Quiz Me)
└── requirements.txt
```

---

## Running it locally

```bash
git clone https://github.com/HarshKaushik2203/Talk-to-My-Notes.git
cd Talk-to-My-Notes
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

Create a `.env` file in the project root:
```
GROQ_API_KEY=your_groq_api_key_here
```

Add your own notes into the relevant `data/<category>/` folders, then run:
```bash
streamlit run app.py
```

The first run automatically builds the vector store from whatever is in `data/`.

---

## What I'd improve next

- Tighten the quiz question-generation prompt to reduce occasional invented specifics not present in the source text
- Add semantic routing (classify the question's likely source before retrieval) to reduce noisy/irrelevant chunks showing up alongside the correct one
- Expand the evaluation set further and track results over time as the corpus grows
