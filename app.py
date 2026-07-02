import os
import sqlite3
import logging

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_groq import ChatGroq

# =====================================================
# Logging Configuration
# =====================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

# =====================================================
# Load Environment Variables
# =====================================================

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    logging.warning(
        "GROQ_API_KEY is not set. Chat functionality will be unavailable."
    )

# =====================================================
# FastAPI Application
# =====================================================

app = FastAPI(
    title="Context-Aware Customer Support RAG Bot",
    description="""
A Retrieval-Augmented Generation (RAG) chatbot built using FastAPI,
LangChain, Groq LLM, SQLite and Chroma Vector Database.

The chatbot retrieves answers from a company FAQ knowledge base and
personalizes responses using customer information stored in SQLite.
""",
    version="1.0.0"
)

# =====================================================
# Enable CORS
# =====================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================================================
# Resource Initialization (graceful degradation)
# =====================================================

resources_ready = False
embeddings = None
vectorstore = None
llm = None

try:

    missing = [r for r in ("users.db", "company_faq.txt", "chroma_db") if not os.path.exists(r)]

    if missing:
        logging.warning(
            f"Missing required resource(s): {', '.join(missing)}. "
            "Running in degraded mode — chat will be unavailable until all "
            "resources are present on the volume."
        )
    else:

        logging.info("Loading HuggingFace Embedding Model...")

        embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

        # =====================================================
        # Load Chroma Vector Database
        # =====================================================

        logging.info("Loading Chroma Vector Database...")

        vectorstore = Chroma(
            persist_directory="chroma_db",
            embedding_function=embeddings
        )

        # =====================================================
        # Load Groq LLM
        # =====================================================

        logging.info("Loading Groq LLM...")

        llm = ChatGroq(
            groq_api_key=GROQ_API_KEY,
            model_name="llama-3.1-8b-instant"
        )

        resources_ready = True

        logging.info("All resources loaded. Application started successfully.")

except Exception as e:

    logging.exception(f"Failed to initialise resources: {e}. Running in degraded mode.")

# =====================================================
# Request Model
# =====================================================

class ChatRequest(BaseModel):
    user_id: int
    user_query: str

# =====================================================
# SQLite Helper
# =====================================================

def get_user(user_id: int):

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT name, membership_tier FROM users WHERE user_id=?",
        (user_id,)
    )

    user = cursor.fetchone()

    conn.close()

    return user

# =====================================================
# Home Endpoint
# =====================================================

@app.get("/", tags=["General"])
def home():

    return {
        "project": "Context-Aware Customer Support RAG Bot",
        "status": "Running",
        "framework": "FastAPI",
        "llm": "Groq - Llama 3.1 8B Instant",
        "vector_store": "Chroma",
        "database": "SQLite",
        "documentation": "/docs",
        "health": "/health"
    }

# =====================================================
# Health Check
# =====================================================

@app.get("/health", tags=["General"])
def health():

    return {
        "status": "Healthy" if resources_ready else "Degraded",
        "resources_ready": resources_ready,
        "database": "Connected" if resources_ready else "Unavailable",
        "vector_store": "Loaded" if resources_ready else "Unavailable",
        "model": "llama-3.1-8b-instant" if resources_ready else "Unavailable"
    }

# =====================================================
# Chat Endpoint
# =====================================================

@app.post("/chat", tags=["Chat"])
def chat(request: ChatRequest):

    if not resources_ready:

        raise HTTPException(
            status_code=503,
            detail=(
                "The chat service is currently unavailable because one or more "
                "required resources (users.db, company_faq.txt, chroma_db) are "
                "missing. Please upload the required files to the volume and "
                "restart the service."
            )
        )

    logging.info(
        f"User ID: {request.user_id} | Query: {request.user_query}"
    )

    # -----------------------------
    # Validate User
    # -----------------------------

    user = get_user(request.user_id)

    if user is None:

        raise HTTPException(
            status_code=404,
            detail="User not found. Please enter a valid user_id."
        )

    name = user[0]
    membership = user[1]

    # -----------------------------
    # Retrieve Context
    # -----------------------------

    docs = vectorstore.similarity_search(
        request.user_query,
        k=3
    )

    if not docs:

        return {
            "success": False,
            "answer": "I do not have enough information in the provided knowledge base to answer this."
        }

    context = "\n\n".join(
        doc.page_content for doc in docs
    )

    # -----------------------------
    # Prompt
    # -----------------------------

    prompt = f"""
You are an AI customer support assistant.

You are speaking with:

Name: {name}
Membership Tier: {membership}

Answer the user's question using ONLY the context provided below.

If the answer is not available in the context, say exactly:

"I do not have enough information in the provided knowledge base to answer this."

Context:
{context}

User Question:
{request.user_query}

Answer:
"""

    # -----------------------------
    # Generate Response
    # -----------------------------

    try:

        response = llm.invoke(prompt)

        logging.info("Response generated successfully.")

        return {

            "success": True,

            "user": {

                "user_id": request.user_id,
                "name": name,
                "membership_tier": membership

            },

            "question": request.user_query,

            "answer": response.content

        }

    except Exception as e:

        logging.exception("Error while generating response")

        raise HTTPException(
            status_code=500,
            detail=f"An error occurred while generating the response: {str(e)}"
        )

# =====================================================
# Entry Point
# =====================================================

if __name__ == "__main__":

    uvicorn.run("app:app", host="0.0.0.0", port=8000)