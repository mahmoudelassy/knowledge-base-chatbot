# 🧠 Knowledge Base Chatbot

A production-ready **Retrieval-Augmented Generation (RAG)** system that turns any PDF document into an intelligent, queryable chatbot. Built with **FastAPI**, **ChromaDB**, and **OpenAI GPT-4o** via **GitHub Models**, and fully containerized with **Docker Compose**.

---

## ✨ What is RAG?

**Retrieval-Augmented Generation (RAG)** is an AI architecture pattern that **grounds** a large language model's answers in real, specific data — instead of relying on the model's general training knowledge.

Here's how it works in 3 steps:

1. **Index**: Your PDF is parsed, split into chunks, and each chunk is converted into a vector (embedding) and stored in ChromaDB.
2. **Retrieve**: When a question comes in, the system finds the most relevant chunks from ChromaDB using vector similarity search.
3. **Generate**: The relevant chunks are passed to GPT-4o as context, and it generates a grounded, accurate answer.

This ensures the chatbot **only answers based on your document**, eliminating hallucinations.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     Docker Network                       │
│                                                          │
│  ┌──────────────────────┐    ┌────────────────────────┐  │ 
│  │      API Service     │    │   ChromaDB Service     │  │
│  │  (FastAPI + uvicorn) │───▶│  (Vector Database)    │  |
│  │      Port: 8002      │    │      Port: 8001        │  │
│  └──────────┬───────────┘    └────────────────────────┘  │
│             │                                            │
└─────────────┼────────────────────────────────────────────┘
              │
              ▼
     GitHub Models API
  ┌──────────────────────┐
  │  text-embedding-3-large  (Embeddings)
  │  gpt-4o                  (Chat/Generation)
  └──────────────────────┘
```

---

## 🧩 Project Structure

```
knowledge-base-chatbot/
│
├── app/
│   ├── api/
│   │   └── main.py           # FastAPI app, POST /query endpoint
│   ├── core/
│   │   └── config.py         # Central config (paths, model names, chunking params)
│   └── rag/
│       ├── loader.py         # Reads and extracts text from PDF
│       ├── chunker.py        # Splits text into overlapping chunks
│       ├── embeddings.py     # Converts text to vectors via GitHub Models
│       ├── vectorstore.py    # Stores/queries vectors in ChromaDB
│       └── engine.py         # Orchestrates the full RAG pipeline
│
├── data/
│   └── knowledge.pdf         # 📄 Your knowledge base document (place it here)
│
├── Docker/
│   └── Dockerfile            # API service Docker image
│
├── docker-compose.yml        # Spins up API + ChromaDB together
├── requirements.txt          # Python dependencies
└── .env                      # API keys (not committed to git)
```

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **API** | FastAPI + Uvicorn | REST API server |
| **LLM** | GPT-4o (GitHub Models) | Answer generation |
| **Embeddings** | text-embedding-3-large (GitHub Models) | Text vectorization |
| **Vector DB** | ChromaDB | Semantic similarity search |
| **PDF Parsing** | PyPDF | Extract text from PDF |
| **Text Splitting** | LangChain Text Splitters | Chunk the document |
| **Orchestration** | LangChain Core | Connect all components |
| **Containerization** | Docker + Docker Compose | Reproducible deployments |

---

## 🚀 Getting Started

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) & [Docker Compose](https://docs.docker.com/compose/install/)
- A [GitHub Personal Access Token](https://github.com/settings/tokens) with access to **GitHub Models**

### 1. Clone the repository

```bash
git clone https://github.com/your-username/knowledge-base-chatbot.git
cd knowledge-base-chatbot
```

### 2. Add your PDF document

Place your PDF file in the `data/` directory and name it `knowledge.pdf`:

```bash
cp /path/to/your/document.pdf data/knowledge.pdf
```

### 3. Configure environment variables

Create a `.env` file in the root directory:

```env
OPENAI_API_KEY=your_github_token_here
```

> **Note:** GitHub Models uses the same interface as OpenAI. Your GitHub PAT goes in the `OPENAI_API_KEY` variable.

### 4. Start the application

```bash
docker-compose up --build
```

This will:
- Build the API Docker image
- Pull and start the ChromaDB server container
- Start the FastAPI server
- Automatically load, chunk, embed, and index your PDF on startup

Your API is now live at `http://localhost:8002` 🎉

---

## 📡 API Reference

### `POST /query`

Ask a question about your document.

**Request:**
```bash
curl -X POST http://localhost:8002/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the main topic of this document?"}'
```

**Response:**
```json
{
  "question": "What is the main topic of this document?",
  "answer": "The document covers..."
}
```

### Swagger UI

FastAPI provides interactive API documentation out of the box:

```
http://localhost:8002/docs
```

---

## 🗄️ Inspecting the Vector Database

ChromaDB's REST API is exposed on port `8001`. You can inspect your stored data at any time.

**List all collections:**
```bash
curl http://localhost:8001/api/v2/tenants/default_tenant/databases/default_database/collections
```

**View Swagger UI for ChromaDB:**
```
http://localhost:8001/docs
```

---

## ⚙️ Configuration

All tuneable parameters live in [`app/core/config.py`](app/core/config.py):

| Parameter | Default | Description |
|---|---|---|
| `CHUNK_SIZE` | `500` | Number of characters per chunk |
| `CHUNK_OVERLAP` | `50` | Overlap between chunks (helps context continuity) |
| `TOP_K` | `3` | Number of chunks retrieved per query |
| `EMBEDDING_MODEL_NALE` | `text-embedding-3-large` | GitHub Models embedding model |

---

## 🔄 How a Query Flows Through the System

```
User sends POST /query {"question": "..."}
         │
         ▼
   FastAPI (main.py)
         │
         ▼
   RAGEngine.generate_answer()
         │
         ├──► EmbeddingModel: embed the question → vector
         │
         ├──► VectorStore.search(): find top-3 similar chunks in ChromaDB
         │
         ├──► Build messages:
         │      SystemMessage: "Use only the context below..."
         │      HumanMessage:  context chunks + question
         │
         └──► ChatOpenAI (gpt-4o): generate final answer
                    │
                    ▼
         Return answer to user
```

---

## 📦 Key Design Decisions

- **Singleton RAG Engine**: The engine is initialized once when the FastAPI app starts. PDF loading, chunking, and embedding happen only once — queries are fast because they only do retrieval + generation.
- **Separate ChromaDB Container**: ChromaDB runs as its own microservice, making the vector database independently scalable and inspectable.
- **GitHub Models**: Using GitHub's hosted inference endpoint means zero local GPU required — no model downloads, no PyTorch, minimal Docker image size.
- **Strict Grounding Prompt**: The LLM is explicitly instructed to only answer from the provided context, preventing hallucination.

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you'd like to change.

---

## 📄 License

This project is licensed under the MIT License.
