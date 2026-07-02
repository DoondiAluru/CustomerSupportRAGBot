# Context-Aware Customer Support RAG Bot

## Overview

This project implements a **Retrieval-Augmented Generation (RAG)** based customer support chatbot that answers customer queries using a company FAQ knowledge base while personalizing responses with customer information stored in an SQLite database.

The application combines semantic search using **Chroma Vector Database** with **Groq LLM** to generate accurate, context-aware, and hallucination-safe responses.

---

# Features

- Retrieval-Augmented Generation (RAG)
- Semantic search using ChromaDB
- Personalized responses using SQLite user data
- FastAPI REST API
- HuggingFace sentence embeddings
- Groq LLM integration
- Hallucination-safe prompt design
- Interactive Swagger API documentation
- Comprehensive error handling

---

# Tech Stack

- Python 3.10+
- FastAPI
- LangChain
- Groq API
- ChromaDB
- SQLite
- HuggingFace Embeddings
- Uvicorn

---

# Project Structure

```
CustomerSupportRAGBot/
│
├── app.py                  # FastAPI backend
├── ingest.py               # Document ingestion & vector creation
├── create_db.py            # SQLite database creation
├── company_faq.txt         # FAQ knowledge base
├── users.db                # SQLite database
├── chroma_db/              # Local vector database
├── requirements.txt
├── README.md
├── .env.example
└── .gitignore
```

---

# RAG Pipeline

The chatbot follows the Retrieval-Augmented Generation workflow below.

```
User Question
      │
      ▼
Retrieve User Information
(SQLite Database)
      │
      ▼
Semantic Search
(Chroma Vector Database)
      │
      ▼
Top Relevant FAQ Chunks
      │
      ▼
Prompt Construction
(User Context + Retrieved Context)
      │
      ▼
Groq LLM
      │
      ▼
Personalized Answer
```

---

# Document Chunking

The FAQ document is processed using **RecursiveCharacterTextSplitter**.

Configuration:

- Chunk Size: **500**
- Chunk Overlap: **100**

This ensures that:

- Long documents are divided into meaningful chunks.
- Important information is preserved across chunk boundaries.
- Retrieval quality is improved.

---

# Embedding Generation

The project uses the HuggingFace embedding model:

```
sentence-transformers/all-MiniLM-L6-v2
```

Each chunk is converted into vector embeddings and stored locally using **ChromaDB**.

---

# SQLite User Context

Customer information is stored in SQLite.

### Table

| user_id | name | membership_tier |
|---------|------|-----------------|
|101|Riya Sharma|Gold|
|102|Aman Verma|Silver|
|103|Neha Iyer|Platinum|

The chatbot retrieves user details before generating a response and includes the membership tier in the prompt to personalize answers.

---

# Prompt Design

The chatbot follows a hallucination-safe prompt.

```
You are an AI customer support assistant.

You are speaking with:

Name: {name}

Membership Tier: {membership}

Answer the user's question using ONLY the context provided below.

If the answer is not available in the context, respond:

"I do not have enough information in the provided knowledge base to answer this."
```

This ensures that responses are grounded in the retrieved FAQ context and reduces hallucinations.

---

# Error Handling

The application handles the following cases:

- Invalid user ID
- Missing API key
- Missing vector database
- Missing SQLite database
- Missing FAQ file
- No relevant context found
- Groq API errors
- Internal server errors

---

# Installation

## Clone Repository

```bash
git clone <repository-url>
cd CustomerSupportRAGBot
```

---

## Create Virtual Environment

```bash
python -m venv venv
```

---

## Activate Environment

Windows

```bash
venv\Scripts\activate
```

Linux/macOS

```bash
source venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Configure Environment Variable

Create a `.env` file.

```env
GROQ_API_KEY=your_api_key
```

---

## Create SQLite Database

```bash
python create_db.py
```

---

## Generate Vector Database

```bash
python ingest.py
```

---

## Run the Application

```bash
uvicorn app:app --reload
```

Application:

```
http://127.0.0.1:8000
```

Swagger Documentation:

```
http://127.0.0.1:8000/docs
```

---

# API Endpoint

## POST /chat

### Request

```json
{
  "user_id": 101,
  "user_query": "What is the refund policy?"
}
```

### Response

```json
{
  "success": true,
  "user": {
    "user_id": 101,
    "name": "Riya Sharma",
    "membership_tier": "Gold"
  },
  "question": "What is the refund policy?",
  "answer": "Customers may request a refund within 14 days..."
}
```

---

# Test Cases

### Test Case 1

**Input**

```json
{
  "user_id": 101,
  "user_query": "What is the refund policy?"
}
```

**Expected**

Returns refund policy personalized for Gold member.

---

### Test Case 2

**Input**

```json
{
  "user_id": 103,
  "user_query": "Do I get premium customer support?"
}
```

**Expected**

Returns Platinum member benefits.

---

### Test Case 3

**Input**

```json
{
  "user_id": 999,
  "user_query": "What are my benefits?"
}
```

**Expected**

```
User not found. Please enter a valid user_id.
```

---

### Test Case 4

**Input**

```json
{
  "user_id": 102,
  "user_query": "Can I cancel my account?"
}
```

**Expected**

Returns account cancellation information from the FAQ.

---

# Deployment

The application can be deployed on Render.

### Build Command

```text
pip install -r requirements.txt
```

### Start Command

```text
uvicorn app:app --host 0.0.0.0 --port $PORT
```

Set the following environment variable in Render:

```
GROQ_API_KEY=your_actual_api_key
```

---

# Note

The assignment specified the Groq model:

```
llama3-8b-8192
```

Since this model has been deprecated by Groq, the application uses:

```
llama-3.1-8b-instant
```

which is the official replacement recommended by Groq.

---

# Evaluation Checklist

- ✔ Correct Retrieval-Augmented Generation pipeline
- ✔ Proper document chunking and embedding generation
- ✔ SQLite-based user personalization
- ✔ Hallucination-safe prompt design
- ✔ Modular and readable code structure
- ✔ Comprehensive error handling
- ✔ Clear setup and execution instructions
- ✔ Easy local execution