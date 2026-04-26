import os
from llama_index.core import (
    VectorStoreIndex, 
    SimpleDirectoryReader, 
    StorageContext, 
    Settings
)
from llama_index.core.node_parser import MarkdownNodeParser
#from llama_index.llms.google_genai import GoogleGenAI
#from llama_index.embeddings.google_genai import GoogleGenAIEmbedding
from llama_index.core.retrievers import QueryFusionRetriever
from llama_index.core.query_engine import RetrieverQueryEngine
from llama_index.core.postprocessor import SentenceTransformerRerank
from llama_index.core.retrievers import QueryFusionRetriever
from llama_index.retrievers.bm25 import BM25Retriever
from llama_index.core.retrievers import QueryFusionRetriever






from llama_index.llms.ollama import Ollama
from llama_index.embeddings.ollama import OllamaEmbedding

Settings.llm = Ollama(model="llama3.2", request_timeout=120.0)
Settings.embed_model = OllamaEmbedding(model_name="nomic-embed-text")

parser = MarkdownNodeParser()

documents = SimpleDirectoryReader("./data").load_data()  # reads all files in /data folder
nodes = parser.get_nodes_from_documents(documents)        # cuts them into chunks
index = VectorStoreIndex(nodes)                           # converts chunks to searchable numbers

bm25_retriever = BM25Retriever.from_defaults(nodes=nodes, similarity_top_k=5)
vector_retriever = index.as_retriever(similarity_top_k=5)


retriever = QueryFusionRetriever(
    [vector_retriever, bm25_retriever],
    num_queries=1,
    mode="reciprocal_rerank",
)

# 5. DEFINE THE RERANKER
# This takes the top results and sorts them by actual relevance
reranker = SentenceTransformerRerank(
    model="BAAI/bge-reranker-base", 
    top_n=3
)

# 6. ASSEMBLE THE ENGINE
query_engine = RetrieverQueryEngine.from_args(
    retriever=retriever,
    node_postprocessors=[reranker]
)

# 7. RUN A TEST
print("-" * 30)
response = query_engine.query("what is the highest wavelenght")
print(f"AI RESPONSE:\n{response}")