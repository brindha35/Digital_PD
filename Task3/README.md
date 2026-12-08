# Enterprise Document RAG – BM25 and Vector Search Baselines

## Project Overview

This project compares two information retrieval methods: BM25 keyword search and Vector semantic search.

## Technologies Used

- Python
- BM25 (`rank_bm25`)
- ChromaDB
- Sentence Transformers
- `all-MiniLM-L6-v2`

## Search Methods

### 1. BM25 Search
BM25 is a keyword-based retrieval method. It ranks documents based on matching words between the query and document.

### 2. Vector Search
Vector search uses embeddings to retrieve documents based on semantic similarity and meaning.

## Evaluation

Tested 10 questions using both BM25 and Vector Search. Each method was evaluated based on whether the correct chunk appeared in its top 3 results.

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

1. BM25 performs better for exact keywords, employee names, leave IDs, and codes.
2. Vector Search performs better for meaning-based questions and natural-language variations.
3. BM25 may miss relevant documents when the query uses different wording.
4. Vector Search can retrieve semantically similar but incorrect records when exact IDs are important.

## Conclusion

BM25 and Vector Search have different strengths. Combining both methods in a hybrid search system can improve retrieval accuracy by using exact keyword matching and semantic understanding together.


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