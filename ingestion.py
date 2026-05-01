# for pdf ingestion

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Qdrant
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from pathlib import Path
from config import (
    DATA_DIR,
    QDRANT_URL,
    DRUG_COLLECTION,
    EMBEDDING_MODEL,
    EMBEDDING_DIM,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
)


def ingest_pdf(pdf_path: str):
    #create client
    client = QdrantClient(url=QDRANT_URL)

    #create collection if  not exists
    if not client.collection_exists(DRUG_COLLECTION):
        client.create_collection(
            collection_name=DRUG_COLLECTION,
            vectors_config=VectorParams(size=EMBEDDING_DIM, distance=Distance.COSINE),
        )

    #build already_ingested set
    already_ingested = {
        point.payload.get("source") 
        for point in client.scroll(DRUG_COLLECTION)[0]
    }

    docs = []
    if str(pdf_path) in already_ingested:
        print(f"Skipping {pdf_path} — already ingested")
        return "already ingested"
    loader = PyPDFLoader(str(pdf_path))
    docs.extend(loader.load())

    # chunking
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
    chunks = text_splitter.split_documents(documents=docs)

    # vector embedding
    embeddings = OllamaEmbeddings(
        model=EMBEDDING_MODEL,
        dimensions=EMBEDDING_DIM,
    )


    if not chunks:
        print("No new documents to ingest.")
    else:
        qdrant = Qdrant.from_documents(
        documents=chunks,
        embedding=embeddings,
        url=QDRANT_URL,
        collection_name=DRUG_COLLECTION,
    )
        return "Indexing is done."
   

if __name__ == "__main__":
    # keep the original loop here so you can still run it manually
    for pdf_path in Path(DATA_DIR).glob("*.pdf"):
        ingest_pdf(str(pdf_path))



