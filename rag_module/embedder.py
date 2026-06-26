from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv

class Embedder:
    def __init__(self):
        load_dotenv()
        self.embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

    def embed_documents(self, documents):
        return self.embeddings.embed_documents(documents)

    def embed_query(self, query):
        return self.embeddings.embed_query(query)