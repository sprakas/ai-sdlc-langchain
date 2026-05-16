import os

from langchain_ollama import ChatOllama

llm = ChatOllama(model=os.getenv('LLAMA_MODEL', 'llama3.1:8b'), temperature=0)
