# Algo Lab (data structures and algorithms)

- **Base URL:** https://byte-sized-algorithms.vercel.app/
- **Author:** Dilum Sanjaya
- **Route pattern:** hash routes, `https://byte-sized-algorithms.vercel.app/#/<slug>/<step>`. Start at `/1`, for example `#/big-o/1`.
- **Interactivity (verified):** an isometric diagram that moves as you advance. Each lesson has a step timeline (7 steps for Big-O), Back/Next, arrow-key stepping, a pseudocode panel and a "steps taken" counter. Also has Practice, Cheatsheets, Challenges and Progress tabs (not explored).
- **Quirks:** JavaScript only. 86 lessons in 14 sections.

## Topic to URL (all prefixed `https://byte-sized-algorithms.vercel.app/#/` and suffixed `/1`)

| Section | Slugs |
|---|---|
| 01 Foundations | big-o, memory, recursion, divide-and-conquer |
| 02 Arrays and strings | arrays, dynamic-arrays, two-pointers, sliding-window, prefix-sums, maximum-subarray, merge-intervals, pattern-matching, kmp, matrices |
| 03 Linked lists | linked-lists, doubly-linked-lists, fast-slow, reversing-a-list, merge-sorted-lists, lru-cache |
| 04 Stacks and queues | stacks, balanced-brackets, queues, circular-buffer, deques, monotonic-stack, monotonic-queue |
| 05 Hashing | hash-tables, collision-handling, resizing, sets-and-maps, bloom-filters |
| 06 Trees | binary-trees, tree-traversals, lowest-common-ancestor, binary-search-trees, bst-deletion, balanced-trees, tries, segment-trees |
| 07 Heaps | binary-heaps, building-a-heap, priority-queues, top-k, median-of-a-stream, heap-sort |
| 08 Graphs | graph-representation, breadth-first-search, depth-first-search, connected-components, cycle-detection, topological-sort, strongly-connected-components, shortest-paths, bellman-ford, floyd-warshall, union-find, minimum-spanning-trees, prims-algorithm |
| 09 Sorting and searching | binary-search, binary-search-on-answer, simple-sorts, merge-sort, quick-sort, quickselect, counting-radix-sort, stability-and-limits |
| 10 Greedy | interval-scheduling, huffman-coding, when-greedy-fails |
| 11 Backtracking | subsets, permutations, n-queens, maze |
| 12 Dynamic programming | memoization, tabulation, grid-paths, knapsack, coin-change, longest-increasing-subsequence, sequences, edit-distance |
| 13 Bit manipulation | bits-and-masks, bit-tricks, bitsets |
| 14 Hard problems | p-vs-np |

## Keyword hints for matching a question to a slug

- "shortest path" -> shortest-paths. "BFS" -> breadth-first-search. "DFS" -> depth-first-search.
- "DSU", "disjoint set" -> union-find. "MST", "Kruskal" -> minimum-spanning-trees. "Prim" -> prims-algorithm.
- "hash map", "dictionary" -> hash-tables. "bloom" -> bloom-filters. "LRU" -> lru-cache.
- "heap", "priority queue" -> binary-heaps, priority-queues. "autocomplete", "prefix tree" -> tries.
- "DP", "memo" -> memoization. "knapsack" -> knapsack. "LCS", "edit distance" -> edit-distance, sequences.
- "time complexity", "O(n)" -> big-o. "two sum" style questions -> two-pointers or hash-tables.
- "Dijkstra" has no lesson of its own in the menu; link shortest-paths as the closest match (not confirmed that it covers Dijkstra specifically).
