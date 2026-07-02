from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

print("=" * 50)
print("Loading FAQ document...")
print("=" * 50)

# Load FAQ document
loader = TextLoader("company_faq.txt", encoding="utf-8")
documents = loader.load()

print(f"Loaded {len(documents)} document(s).")

print("\nSplitting into chunks...")

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=100
)

docs = text_splitter.split_documents(documents)

print(f"Created {len(docs)} chunks.")

print("\nLoading embedding model...")
print("This may take a minute on the first run...")

embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

print("\nCreating Chroma vector database...")

vectorstore = Chroma.from_documents(
    documents=docs,
    embedding=embeddings,
    persist_directory="chroma_db"
)

print("\n Chroma Vector Database created successfully!")
print("Saved in folder: chroma_db")