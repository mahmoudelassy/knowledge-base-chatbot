from langchain_community.vectorstores import Chroma
import chromadb

class VectorStore:
    """
    Chroma-based vector store for document retreival
    """

    def __init__(self, embeddings):
        self.embeddings=embeddings
        self.client = chromadb.HttpClient(host="chromadb", port=8000)
        self.store=None

    def build(self, texts):
        """
        Build Chroma index from text chunks.
        """
        self.store=Chroma.from_texts(
            texts=texts,
            embedding=self.embeddings.model,
            client=self.client,
            collection_name="my_knowledge_base"
        )

    def search(self, query:str, k:int=3):
        """
        Retrive tok-k relvant chunks
        """
        if self.store is None:
            raise ValueError("Vector Store not initialized")
    
        docs=self.store.similarity_search(query, k=k)
        return [doc.page_content for doc in docs]
        