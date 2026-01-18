📁 Project Structure
Overview

This document describes the directory layout of CryptoLive Intelligence, a real-time Retrieval-Augmented Generation (RAG) system for cryptocurrency news.

The structure is designed to ensure:

Clear separation of concerns

Easy scalability

Testability

Production readiness

🗂️ Directory Tree
.
├── src/
│   ├── api/
│   │   ├── server.py           # FastAPI query server
│   │   └── __init__.py
│   │
│   ├── connectors/
│   │   ├── news_connector.py   # NewsAPI & GNews connectors (Pathway)
│   │   └── __init__.py
│   │
│   ├── rag/
│   │   ├── retriever.py        # RAG query logic
│   │   ├── index_builder.py    # Vector index construction
│   │   └── __init__.py
│   │
│   ├── transformations/
│   │   ├── preprocessing.py   # Text cleaning & normalization
│   │   ├── deduplication.py   # URL & content deduplication
│   │   └── __init__.py
│   │
│   ├── utils/
│   │   ├── logger.py           # Loguru logging setup
│   │   └── __init__.py
│   │
│   └── main.py                 # Pathway pipeline entry point
│
├── tests/
│   ├── test_api.py
│   ├── test_connectors.py
│   ├── test_rag_system.py
│   ├── test_transformations.py
│   └── __init__.py
│
├── cache/                      # Pathway runtime cache (ignored by git)
├── persistence/                # Vector store persistence (ignored by git)
├── logs/                       # Application logs (ignored by git)
├── demo_data/                  # Demo / simulated input data
│
├── Dockerfile                  # Production Docker image
├── docker-compose.yml          # Multi-service orchestration
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variable template
├── .gitignore
│
├── README.md                   # Project documentation
├── PROJECT_STRUCTURE.md        # This file
└── LICENSE

🔍 Key Directories Explained
src/

Contains the full application source code.

src/main.py

Entry point for the Pathway streaming pipeline

Starts ingestion, preprocessing, deduplication, and vector indexing

src/api/

FastAPI server for user queries

Exposes /query, /health, /stats endpoints

src/connectors/

Real-time news ingestion connectors

Uses Pathway Python connectors for streaming input

src/rag/

Core RAG logic

Handles retrieval, context building, and LLM response generation

src/transformations/

Text cleaning, normalization, enrichment

Deduplication strategies

src/utils/

Logging and shared utilities

🧪 tests/

Contains unit tests for:

API endpoints

Connectors

RAG system logic

Transformation functions

Designed to run via:
pytest

📦 Runtime Directories (Ignored by Git)
Directory	Purpose
cache/	Pathway runtime cache
persistence/	Vector index snapshots
logs/	Application logs
demo_data/	Demo data for testing
🚀 Design Principles

Separation of concerns

Stateless services where possible

Environment-driven configuration

Streaming-first architecture

Testability & observability

🔮 Future Extensions

Add multi-language support

Add sentiment & trend analysis

Add hybrid BM25 + vector retrieval

Add UI dashboard

Add Kafka / WebSocket ingestion