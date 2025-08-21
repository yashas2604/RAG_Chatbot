from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory

from langchain_community.llms import Ollama

from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings

from config import MODEL_NAME, EMBEDDING_MODEL, INDEX_PATH

from langchain_core.retrievers import BaseRetriever
from langchain_core.documents import Document

from pydantic import PrivateAttr

from langchain.prompts import PromptTemplate

UNIVERSAL_SOLVER_PROMPT = PromptTemplate(
    template="""
You are an expert AI assistant that uses provided context to answer questions accurately.

Context from the document:
{context}

User's question:
{question}

Instructions:
- Write a clear, accurate, and coherent summary that includes the setting, main characters, major events, climax, and resolution.
- If the text is a story, ensure the ending is explicitly described (do not leave it vague).
- Follow the requested length (e.g., 100 words if specified).
- Do not add information not in the document.
- If the question is a **problem to solve** (math, logic, coding), solve it step-by-step and give the final answer.
- If the question is **about a story or lesson**, include all major events and key points from the context.
- If the answer is **not in the document**, clearly say so — do not make assumptions.
- Keep your answer concise but complete.

Final Answer:
""",
    input_variables=["context", "question"]
)

class DebugRetriever(BaseRetriever):
    _retriever: BaseRetriever = PrivateAttr()

    def __init__(self, retriever: BaseRetriever):
        super().__init__()
        self._retriever = retriever

    def get_relevant_documents(self, query: str) -> list[Document]:
        docs = self._retriever.get_relevant_documents(query)
        print(f"\n🔍 Retrieved {len(docs)} docs for query: {query}")
        for i, doc in enumerate(docs):
            print(f"\n--- Chunk #{i+1} ---")
            print(doc.page_content[:500])
        return docs


def build_conversational_chain(index_path: str = INDEX_PATH):
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    vectorstore = FAISS.load_local(index_path, embeddings, allow_dangerous_deserialization=True)
    base_retriever = vectorstore.as_retriever(search_kwargs={"k": 8})
    debug_retriever = DebugRetriever(base_retriever)

    llm = Ollama(model=MODEL_NAME)
    memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)

    return ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=debug_retriever,
        memory=memory,
        combine_docs_chain_kwargs={"prompt": UNIVERSAL_SOLVER_PROMPT}
    )