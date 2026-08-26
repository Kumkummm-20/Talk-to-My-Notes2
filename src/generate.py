import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from src.vectorstore import get_vectorstore

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    api_key=os.getenv("GROQ_API_KEY"),
)

def answer_question(question, k=3):
    vectorstore = get_vectorstore()
    results = vectorstore.similarity_search(question, k=k)

    context = "\n\n".join(doc.page_content for doc in results)

    prompt = f"""Answer the question using only the context below. 
If the context doesn't contain the answer, say you don't know.

Context:
{context}

Question: {question}

Answer:"""

    response = llm.invoke(prompt)
    return response.content, results
def generate_question(chunk_content):
    prompt=f"""Based on the content below, write ONE quiz question that tests understanding of it. 
Do not include the answer. Just output the question, nothing else.

Content:
{chunk_content}

Question:"""

    response=llm.invoke(prompt)
    return response.content
def evaluate_answer(chunk_content,question,user_answer):
    prompt=f"""You are grading a student's answer to a quiz question, based on the source content below.
    
    Source Content:
{chunk_content}

Question: {question}
Student's Answer: {user_answer}
Judge whether the student's answer is correct, partially correct, or incorrect. 
Explain briefly why, referencing the source content. Be encouraging but honest."""

    response=llm.invoke(prompt)
    return response.content


# if __name__ == "__main__":
#     question = "how does the stock spanner algorithm work"
#     answer, sources = answer_question(question)

#     print("Question:", question)
#     print("\nAnswer:\n", answer)
#     print("\n--- Sources used ---")
#     for doc in sources:
#         print(f"- {doc.metadata['source']}")
# if __name__ == "__main__":
#     from vectorstore import get_random_chunk

#     chunk=get_random_chunk("processors_lab")
#     question=generate_question(chunk['content'])
#     print("Source content:\n", chunk['content'])
#     print("\nGenerated question:\n", question)

if __name__== "__main__":
    from vectorstore import get_random_chunk

    chunk=get_random_chunk("processors_lab")
    question=generate_question(chunk['content'])
    print("Source content:\n", chunk['content'])
    print("\nGenerated question:\n", question)

    user_answer=input("\nYour answer: ")
    feedback=evaluate_answer(chunk['content'],question,user_answer)
    print("\nEvaluation:\n", feedback)