- Why are we using it?
- What alternatives exist?
- What are its limitations?
- What would make us replace it?


Language  --    Python 3.11
Backend	  --    FastAPI
Frontend  -- 	React + Vite

Embeddings	Sentence Transformers::
--It convert text into the vector embeddings allowing meachine to understand the meaining , 
    -- tokenization :broke text into tokens
    -- transformer encoding :understand contextual relationship between tokens using attention.
    -- pooling:combines token embeddings into single sentence embedding
    -- Normalization :convert vecotr into unit length vector.

    MiniLM, BGE, E5

    Alternatives:
    1.FastEmbed
    2.Hugging Face Transformers
    3.Text Embeddings Inference -- Production grade Embedding framework
    4.Google Gemini Embeddings -- multilingual

    Limitations::
    limited input length
    





Vector index	        FAISS ::

Sparse retrieval	    BM25  ::


Reranking	Cross-Encoder
Agent orchestration	LangGraph
LLM provider	AWS Bedrock (proposed)
Cache	Redis
Database	PostgreSQL
Evaluation	RAGAS
Testing	Pytest
Load testing	Locust
Deployment	Docker