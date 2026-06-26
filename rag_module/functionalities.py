from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from src.db.utils import PostgresDBUtils
from langchain_openai import OpenAIEmbeddings
class Functionalities:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini")

    def summarize_contract(self, contract_document):
        with open(f"src/uploads/{contract_document}", "r") as f:
            contract_content = f.read()
        prompt = PromptTemplate(
            template="Summarize the following contract document: {contract_content}",
            input_variables=["contract_content"]
        )
        chain = prompt | self.llm
        summary = chain.invoke({"contract_content": contract_content}).content
        return summary
    
    def query_documents(self, query):
        db = PostgresDBUtils()
        embedding_model = OpenAIEmbeddings()
        query_embedding = embedding_model.embed_query(query)
        embedding_df = db.get_embeddings(query_embedding)
        return embedding_df
    
    @staticmethod
    def build_llm_context(similar_chunks):
        llm_context = "\n".join([chunk.page_content for chunk in similar_chunks])
        return llm_context
    
    @staticmethod
    def build_llm_context_from_embedding_df(embedding_df):
        llm_context = "\n".join([row.content for i,row in embedding_df.iterrows()])
        return llm_context
        
    def answer_question(self, query, llm_context):
        prompt = PromptTemplate(
            template="Answer the following question: {query} based on the following context: {llm_context}.Don't hallucinate any information, just answer the question based on the context.If there is no related information in the context,say no information found related to your question..",
            input_variables=["query","llm_context"]
        )
        chain = prompt | self.llm
        answer = chain.invoke({"query": query, "llm_context": llm_context}).content
        return answer