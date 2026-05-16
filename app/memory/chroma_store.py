from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma

embeddings = OllamaEmbeddings(model="llama3.1:8b")


vector_store = Chroma(
    collection_name="engineering_memory",
    embedding_function=embeddings,
    persist_directory="./chroma_db",
)


def save_architecture(architecture: str):
    vector_store.add_texts([architecture])


def retrieve_context(query: str):
    docs = vector_store.similarity_search(query, k=3)

    return "\n\n".join([doc.page_content for doc in docs])
