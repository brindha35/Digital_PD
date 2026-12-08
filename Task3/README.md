# Task 1 – BM25 and Vector Search Baselines

## Project Overview

This task compares BM25 keyword-based search and Vector semantic search using enterprise document chunks.

## Technologies Used

- Python
- rank_bm25
- ChromaDB
- Sentence Transformers
- all-MiniLM-L6-v2

## Implementation

- Built a BM25 index using all document chunks.
- Implemented `bm25_search(query, k)` for keyword-based retrieval.
- Implemented `vector_search(query, k)` for semantic retrieval.
- Tested 10 questions covering exact keywords, employee names, leave IDs, and meaning-based queries.
- Evaluated whether the correct chunk appeared in the top 3 results.

## Search Evaluation Results

| Question | BM25 Hit | Vector Hit |
|---|---|---|
| What is the status of leave ID L204? | Y | N |
| Find leave record L180 for Nisha | Y | Y |
| What is employee ID 304's leave type? | Y | N |
| What is Rahul's leave record L205 status? | Y | Y |
| Which leave did Suresh request under L177? | Y | Y |
| How can employees request time off? | Y | Y |
| What information should a leave request contain? | Y | Y |
| How are leave requests approved? | N | Y |
| What should employees do when they need time away from work? | Y | Y |
| How can teams maintain work coverage when employees take leave? | N | Y |

## BM25 vs Vector Search – Key Findings

1. BM25 performs well for exact keywords, employee names, and leave IDs.
2. Vector Search performs well for meaning-based questions and different wording.
3. BM25 may miss relevant results when the query uses different words.
4. Vector Search may retrieve similar but incorrect records when exact IDs are important.

## Conclusion

BM25 and Vector Search have
## Cross-Encoder Reranker

### Implementation
- Retrieved top 20 documents using Hybrid Search.
- Used Cross-Encoder model: `cross-encoder/ms-marco-MiniLM-L-6-v2`.
- Reranked retrieved documents and selected the top 5 results.

### Evaluation
- Evaluated using 10 questions.
- Average rank before reranking: 1.5
- Average rank after reranking: 1.0
- Average reranking latency: 602.0 ms

### Bi-Encoder vs Cross-Encoder
- Bi-Encoder generates separate embeddings for queries and documents.
- Cross-Encoder evaluates the query and document together.
- Bi-Encoder is faster for retrieval, while Cross-Encoder improves relevance ranking.
