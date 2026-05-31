from app.core.config import PDF_PATH, CHUNK_SIZE, CHUNK_OVERLAP, EMBEDDING_MODEL_NALE, TOP_K
from app.rag.loader import PDFLoader
from app.rag.chunker import LangchainTextChunker
from app.rag.embeddings import EmbeddingModel
from app.rag.vectorstore import VectorStore

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

class RAGEngine:
    """
    Singleton-style RAG Engine.
    Initialized once and serves all queries
    """

    def __init__(self):
        self.vector_store=None
        self._initialize()

    def _initialize(self):
        load_dotenv()

        text=PDFLoader(PDF_PATH).load()

        chunks=LangchainTextChunker(CHUNK_SIZE, CHUNK_OVERLAP).chunk(text)

        embeddings=EmbeddingModel(EMBEDDING_MODEL_NALE)

        self.vector_store=VectorStore(embeddings)
        self.vector_store.build(chunks)

        self.llm=ChatOpenAI(
            model="gpt-4o",
            openai_api_base="https://models.github.ai/inference"
        )

    def generate_answer(self, question:str):
        """
        Generate an answer using the vector store with a grounded prompt.
        Retrieves top-k chunks and passes them to the LLM with a strict prompt.
        """
        contexts=self.vector_store.search(query=question, k=TOP_K)
        combined_text="\n\n".join(contexts)

        messages = [
            SystemMessage(content=(
                "You are a helpful assistant. Use ONLY the information provided "
                "in the context to answer the user's question. "
                "If the answer is not in the context, respond with 'I don't know'."
            )),
            HumanMessage(content=(
                f"Context:\n{combined_text}\n\n"
                f"Question: {question}"
            ))
        ]

        result = self.llm.invoke(messages)
        return result.content
