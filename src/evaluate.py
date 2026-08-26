EVAL_SET = [
    {"question": "How does the stock spanner algorithm work?", "expected_source": "dsa",
     "expected_answer": "Maintains a stack of (price, span) pairs; pops entries with price <= current price, sums their spans, pushes new pair with total span + 1. O(1) amortized time."},
    {"question": "How do you find the minimum difference in a BST?", "expected_source": "dsa",
     "expected_answer": "Inorder traversal of a BST is sorted, so minimum difference occurs between adjacent nodes in inorder sequence. Track previous value during traversal."},
    {"question": "What is the approach for Jump Game II?", "expected_source": "dsa",
     "expected_answer": "Greedy BFS-style: track current jump's reachable boundary and farthest index seen; increment jump count when boundary is reached."},
    {"question": "How do you reverse a sublist in Reverse Linked List II?", "expected_source": "dsa",
     "expected_answer": "Walk to the node before 'left', then repeatedly move the node right after it to the front of the sublist, right-left times."},
    {"question": "What is the difference between JMP and LOOP in 8086 assembly?", "expected_source": "processors_lab",
     "expected_answer": "JMP is an unconditional jump. LOOP decrements CX and jumps only if CX is nonzero, convenient for fixed-iteration loops."},
    {"question": "What does the REP prefix do in 8086 assembly?", "expected_source": "processors_lab",
     "expected_answer": "Repeats the following string instruction until CX becomes zero, decrementing CX each iteration."},
    {"question": "Why does the 8086 use segmented addressing?", "expected_source": "processors_lab",
     "expected_answer": "Its registers/ALU are 16-bit, so a 16-bit segment (shifted left 4 bits) combined with a 16-bit offset gives a 20-bit address range."},
    {"question": "What does the DF flag control in string operations?", "expected_source": "processors_lab",
     "expected_answer": "Determines whether SI/DI increment or decrement after each operation; CLD clears it (increment), STD sets it (decrement)."},
    {"question": "What is the OSI reference model?", "expected_source": "computer_networks",
     "expected_answer": "A layered model describing network architecture and services, covered in the networks syllabus."},
    {"question": "What is a Hamming code used for?", "expected_source": "computer_networks",
     "expected_answer": "Error detection/correction using parity bits placed at specific positions to identify and fix bit errors."},
        
    {"question": "Why can't you just use a flat 20-bit register directly on the 8086?", "expected_source": "processors_lab",
     "expected_answer": "Because the 8086's internal registers and ALU are only 16-bit wide, so a 20-bit address must be built by combining a 16-bit segment (shifted left 4 bits) with a 16-bit offset."},
    {"question": "If you wanted to copy a block of memory efficiently on the 8086, which instruction combination would you use?", "expected_source": "processors_lab",
     "expected_answer": "MOVS (move string) prefixed with REP, which repeats the copy until CX reaches zero."},
    {"question": "What's the time complexity argument for why the stock spanner approach isn't actually O(n) per call despite the while loop inside it?", "expected_source": "dsa",
     "expected_answer": "Each element is pushed and popped at most once across all calls, so the total work across n calls is O(n), making it O(1) amortized per call, not worst-case O(n) per call."},
    {"question": "Why is inorder traversal specifically useful for finding the minimum difference in a BST, rather than preorder or postorder?", "expected_source": "dsa",
     "expected_answer": "Inorder traversal of a BST visits nodes in sorted order, so the minimum difference must occur between adjacent values in that sequence — preorder/postorder don't produce sorted order."},

   
    {"question": "What is the time complexity of quicksort in the worst case?", "expected_source": None,
     "expected_answer": "NOT_IN_CORPUS"},
    {"question": "What year was the 8086 processor released?", "expected_source": None,
     "expected_answer": "NOT_IN_CORPUS"},
]

from src.vectorstore import get_vectorstore

def evaluate_retrieval(k=3):
    vectorstore=get_vectorstore()
    correct=0
    results_log=[]
    for item in EVAL_SET:
        results=vectorstore.similarity_search(item['question'], k=k)
        retrieved_sources=[doc.metadata['source'] for doc in results]

        if item["expected_source"] is None:
            hit=None
        else:
            hit=item['expected_source'] in retrieved_sources
        if hit:
            correct+=1
        results_log.append({
            "question": item['question'],
            "expected": item['expected_source'],
            "retrieved": retrieved_sources,
            "hit": hit
        })

    # accuracy=correct/len(EVAL_SET)*100
    scorable = [r for r in results_log if r["hit"] is not None]
    correct = sum(1 for r in scorable if r["hit"])
    accuracy = correct / len(scorable) * 100 if scorable else 0
    return accuracy, results_log

# if __name__=="__main__":
#      accuracy,log=evaluate_retrieval()

#      print(f"Retrieval accuracy: {accuracy:.1f}% ({int(accuracy/100*len(EVAL_SET))}/{len(EVAL_SET)})\n")
#      for entry in log:
#          status = "✓" if entry["hit"] else "✗"
#          print(f"{status} Q: {entry['question']}")
#          print(f"   Expected: {entry['expected']} | Retrieved: {entry['retrieved']}")

from src.generate import answer_question,llm

def evaluate_answers():
    scores = []
    results_log = []

    for item in EVAL_SET:
        generated_answer, _ = answer_question(item["question"])

        if item["expected_answer"] == "NOT_IN_CORPUS":
            judge_prompt = f"""The following answer should indicate that the information is NOT available/not known, 
since this question is not covered by the source material.
Rate 5 if the answer correctly says it doesn't know or the info isn't available.
Rate 1 if the answer confidently makes up an answer instead of admitting it doesn't know.
Respond with ONLY a single digit (1-5).

Question: {item['question']}
Generated answer: {generated_answer}

Score:"""
        else:
            judge_prompt = f"""Compare the generated answer to the expected answer for this question.
Rate how well the generated answer captures the key facts of the expected answer, on a scale of 1-5.
Respond with ONLY a single digit (1-5), nothing else.

Question: {item['question']}
Expected answer: {item['expected_answer']}
Generated answer: {generated_answer}

Score:"""

        score_response = llm.invoke(judge_prompt)
        try:
            score = int(score_response.content.strip())
        except ValueError:
            score = 0

        scores.append(score)
        results_log.append({
            "question": item["question"],
            "generated": generated_answer,
            "score": score,
        })

    avg_score = sum(scores) / len(scores)
    return avg_score, results_log


if __name__ == "__main__":
    accuracy, retrieval_log = evaluate_retrieval()
    print(f"Retrieval accuracy: {accuracy:.1f}%\n")

    avg_score, answer_log = evaluate_answers()
    print(f"Average answer quality: {avg_score:.1f} / 5\n")
    for entry in answer_log:
        print(f"Score {entry['score']}/5 — Q: {entry['question']}")