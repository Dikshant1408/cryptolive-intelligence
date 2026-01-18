🚀 CryptoLive Intelligence

CryptoLive Intelligence is a real-time Retrieval-Augmented Generation (RAG) system for cryptocurrency news.
It continuously ingests live news, builds an auto-updating vector index, and provides accurate, source-grounded answers via an API.

This project is built for:

🧠 AI / ML engineers

📊 Crypto analysts

🏆 Hackathons & research demos

🚀 Real-time RAG experimentation

📌 Features

🔄 Live news ingestion (NewsAPI & GNews)

🧹 Preprocessing & deduplication pipeline

🧠 Vector search with Pathway LLM xPack

🤖 LLM-powered answers (OpenAI / GPT models)

⚡ Real-time updates (no re-indexing required)

🌐 FastAPI query server

🐳 Docker & Docker Compose support

🧪 Comprehensive unit tests

🏗️ Architecture Overview
News APIs ──▶ Pathway Pipeline ──▶ Vector Store
                                   │
                                   ▼
                              FastAPI Server
                                   │
                                   ▼
                              User Queries

🧰 Tech Stack

Python 3.10

Pathway (streaming + vector indexing)

OpenAI / GPT models

FastAPI

Docker & Docker Compose

Pytest

Loguru (logging)

⚙️ Getting Started
✅ Prerequisites

Python 3.10+

Docker & Docker Compose (recommended)

API keys:

NewsAPI

GNews

OpenAI

🔑 Environment Setup

Create a .env file (or copy from .env.example):
cp .env.example .env

Add your API keys:
OPENAI_API_KEY=your_key_here
NEWS_API_KEY=your_key_here
GNEWS_API_KEY=your_key_here

🐳 Running with Docker (Recommended)
docker compose up --build

Services:

📡 Pathway vector store → http://localhost:8000

🌐 FastAPI server → http://localhost:8001/docs

▶️ Running Locally (Without Docker)
Install dependencies
pip install -r requirements.txt

Start the Pathway pipeline
python src/main.py

Start the API server
python src/api/server.py

🔍 Querying the System

Example API request:
curl -X POST http://localhost:8001/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the latest news on Bitcoin ETFs?"}'

Response includes:

✅ Answer

📰 Source articles

⏱️ Recency metadata

📊 Relevance scores

🧪 Running Tests
pytest

Includes tests for:

Connectors

RAG system

Transformations

API logic

📁 Project Structure
src/
├── api/              # FastAPI server
├── connectors/       # News data connectors
├── rag/              # RAG logic & retriever
├── transformations/  # Preprocessing & deduplication
├── utils/            # Logging & helpers
├── main.py           # Pathway pipeline entrypoint
tests/                # Unit tests

🔒 Security Notes

❌ Never commit .env files

✅ API keys loaded via environment variables

🔐 Docker images do NOT contain secrets

🚀 Use Cases

Real-time crypto intelligence dashboards

AI-powered news analysis

RAG research & experimentation

Hackathon demos

Streaming knowledge systems

📜 License

This project is released under the MIT License.
You are free to use, modify, and distribute it.

🙌 Acknowledgements

Pathway

OpenAI

NewsAPI & GNews

Open-source community ❤️
