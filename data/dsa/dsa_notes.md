# DSA Notes

## Monotonic Stack Pattern

A monotonic stack maintains elements in increasing or decreasing order as you push onto it, popping elements that violate the order before pushing a new one. Useful for "next greater/smaller element" style problems.

**Stock Spanner**: For each day's stock price, find the number of consecutive previous days (including today) where the price was less than or equal to today's price. Maintain a stack of (price, span) pairs. When a new price comes in, pop all stack entries with price <= current price, summing their spans, then push (current price, total span + 1). This gives O(1) amortized time per call since each element is pushed and popped at most once.

## Binary Tree Traversals

- **Inorder** (left, root, right): For a BST, produces sorted order. Used to construct a BST from a sorted array, or to validate BST properties.
- **Preorder** (root, left, right): Useful for copying/serializing a tree, since the root is visited before its subtrees.
- **Postorder** (left, right, root): Useful when children must be processed before the parent, e.g. computing subtree sizes or deleting a tree.

**Tree construction**: Given inorder + preorder (or inorder + postorder) traversals, a binary tree can be uniquely reconstructed. The first element of preorder (or last of postorder) identifies the root; its position in the inorder sequence splits the array into left and right subtrees, recursively.

**Minimum Difference in BST**: Since inorder traversal of a BST is sorted, the minimum absolute difference between any two nodes must occur between adjacent elements in the inorder sequence. Track the previous visited value during an inorder traversal and update the minimum difference as you go — O(n) time, O(h) space for recursion.

## Linked Lists

**Reverse Linked List II**: Reverse only a sublist from position `left` to `right`. Approach: walk to the node just before `left`, then repeatedly move the node right after it to the front of the sublist (a variant of insertion at head), `right - left` times. Avoids reversing the whole list or using extra space.

## Greedy / BFS

**Jump Game II**: Find the minimum number of jumps to reach the last index, where each element gives the max jump length from that position. Greedy BFS-style approach: track the current jump's reachable boundary and the farthest reachable index seen so far. When you reach the current boundary, increment jump count and update the boundary to the farthest index seen — this simulates BFS "levels" without an explicit queue, giving O(n) time.

## String Problems

**Substring counting (numOfStrings pattern)**: Problems asking to count substrings matching some property often use a sliding window or prefix-count approach rather than checking every substring (which is O(n^2) or worse). Track counts/frequencies as the window expands and contracts, updating a running total instead of recomputing from scratch.
