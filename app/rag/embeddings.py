from langchain_openai import OpenAIEmbeddings

class EmbeddingModel:
    """
    Wrapper around OpenAI embeddings via GitHub Models
    """

    def __init__(self, model_name:str):
        self.model=OpenAIEmbeddings(
            model=model_name,
            openai_api_base="https://models.github.ai/inference"
        )

    def embed_documents(self,texts):
        return self.model.embed_documents(texts)

    def embed_query(self, query:str):
        return self.model.embed_query(query)