# 🤖 AgentX – Agentic AI Multi-Tool Assistant

<p align="center">
  <b>An intelligent AI assistant that understands user queries and automatically selects the right tool to perform the task.</b>
</p>

<p align="center">
  <a href="https://huggingface.co/spaces/ambika6/ds_MENTOR">
    <img src="https://img.shields.io/badge/Live%20Demo-Hugging%20Face-yellow?logo=huggingface" alt="Live Demo"/>
  </a>
  <img src="https://img.shields.io/badge/Python-3.10+-blue?logo=python" alt="Python"/>
  <img src="https://img.shields.io/badge/Framework-LangChain-green" alt="LangChain"/>
  <img src="https://img.shields.io/badge/Agent-Orchestration-blueviolet" alt="Agent Orchestration"/>
  <img src="https://img.shields.io/badge/LLM-Groq-orange" alt="Groq"/>
</p>

## 🚀 Live Demo

**Try AgentX here:**

👉 https://huggingface.co/spaces/ambika6/ds_MENTOR

## 📌 Overview

AgentX is an Agentic AI-powered multi-tool assistant designed to perform different tasks through a unified conversational interface.

Instead of relying on a single AI response, AgentX identifies the user's intent, selects the appropriate specialized tool, executes the operation, and returns a relevant response.

The application integrates Retrieval-Augmented Generation (RAG), Large Language Models (LLMs), mathematical computation, conversation summarization, and web research into one intelligent assistant.

## ✨ Key Features

### 1. 📄 PDF Question Answering (RAG)

- Supports predefined PDF documents and user-uploaded PDF files.
- Allows uploading multiple PDF documents through the interface.
- Extracts text and splits it into manageable chunks.
- Generates semantic embeddings using Hugging Face.
- Stores document embeddings in ChromaDB.
- Retrieves relevant document sections using semantic search.
- Generates context-aware answers using Groq LLM.
- Displays document references and page information.

### 2. 📝 Long Conversation Summarization

- Accepts lengthy conversations and chat histories.
- Supports file-based and pasted-text summarization.
- Extracts important information and key discussion points.
- Identifies decisions and action items.
- Produces concise, structured summaries.

### 3. 🧮 Mathematical Calculation Agent

- Performs arithmetic operations.
- Calculates percentages, averages, and discounts.
- Handles mathematical expressions.
- Supports algebraic calculations where implemented.
- Uses Python-based calculation logic for reliable results.
- Validates mathematical expressions to avoid unsafe execution.

### 4. 🌐 Web Research Agent

- Searches the internet using Tavily API.
- Retrieves relevant information from multiple webpages.
- Summarizes search results.
- Supports comparison of information from different sources.
- Provides source references and clickable URLs.

## 🧠 How It Works

AgentX uses an intelligent agent-routing workflow to identify the appropriate tool for each user request.

1. The user submits a query through the Streamlit interface.
2. The request is sent to the FastAPI backend.
3. The agent analyzes the user's intent.
4. The router selects the appropriate specialized tool.
5. The selected tool performs the requested operation.
6. The result is returned and formatted into a response.
7. The final answer and available sources are displayed in the interface.

### Architecture

```text
                 USER
                   |
                   v
          STREAMLIT FRONTEND
                   |
                   v
            FASTAPI BACKEND
                   |
                   v
          AGENT ROUTER / LLM
                   |
          Intent Identification
                   |
       +-----------+-----------+
       |           |           |
       v           v           v
    PDF RAG    SUMMARIZER   CALCULATOR
       |           |           |
       |           |           |
       |           |           |
       +-----------+-----------+
                   |
                   v
             WEB RESEARCH
                   |
                   v
             TOOL RESULTS
                   |
                   v
            FINAL RESPONSE
```

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| Agent Framework | LangGraph |
| LLM Integration | LangChain |
| Language Model API | Groq |
| Embeddings | Hugging Face |
| Vector Database | ChromaDB |
| RAG Pipeline | LangChain |
| PDF Processing | PyMuPDF |
| Web Search | Tavily API |
| Environment Management | Python-dotenv |

## 📂 Project Structure

```text
AgentX/
│
├── app.py
├── main.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
│
├── agents/
│   ├── graph.py
│   ├── router.py
│   └── state.py
│
├── tools/
│   ├── pdf_rag.py
│   ├── summarizer.py
│   ├── calculator.py
│   └── web_search.py
│
├── src/
│   ├── pdf_loader.py
│   ├── chunking.py
│   ├── embeddings.py
│   ├── vector_store.py
│   ├── retrieval.py
│   └── ingestion.py
│
├── services/
│   ├── llm_service.py
│   └── agent_service.py
│
├── utils/
│   └── prompts.py
│
├── data/
│   ├── preloaded_pdfs/
│   └── chroma_db/
│
├── sample_data/
│
├── scripts/
│
└── tests/
```

## 📄 Document Management

AgentX supports two PDF ingestion methods:

**Preloaded Documents**
- Predefined PDF documents are included in the project.
- Documents are processed and indexed for retrieval.
- Users can ask questions without uploading those documents again.

**User-Uploaded Documents**
- Users can upload their own PDF files through the Streamlit interface.
- Uploaded documents are processed dynamically.
- Relevant document chunks are retrieved when users ask questions.

Both document sources are available through the RAG retrieval workflow.

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd AgentX
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment:

**Windows**
```bash
venv\Scripts\activate
```

**Linux / macOS**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

```env
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
```

API keys:

- Groq: https://console.groq.com/keys
- Tavily: https://app.tavily.com/

**Important:** Never commit your actual `.env` file or API keys to GitHub.

### 5. Run the Application

```bash
streamlit run app.py
```

The Streamlit interface starts the local FastAPI backend when configured for local execution.

Open the local URL displayed in your terminal.

## 💡 Example Queries

| Task | Example Query |
|---|---|
| PDF RAG | Explain the difference between overfitting and underfitting from my documents. |
| PDF RAG | What are the main concepts discussed in my uploaded PDF? |
| Summarization | Summarize this conversation and identify the action items. |
| Calculator | Calculate 18% of 25,000. |
| Calculator | Solve 2x + 3 = 11. |
| Web Research | Research the latest developments in Agentic AI. |
| Web Research | Compare RAG and fine-tuning using multiple sources. |

## 🔐 Security and Reliability

- API keys are managed through environment variables and deployment secrets.
- Mathematical expressions are validated before calculation.
- Document metadata helps distinguish preloaded and user-uploaded files.
- Session identifiers are used to separate user-uploaded document collections.
- Invalid and unsupported files are handled with error messages.

## 🌍 Deployment

The application is deployed using **Hugging Face Spaces**.

**Live Application:** https://huggingface.co/spaces/ambika6/ds_MENTOR

Users can access the application through their browser without installing the project locally.

## 🎯 Project Objectives

- Build an intelligent multi-tool AI assistant.
- Implement document-based question answering using RAG.
- Integrate multiple specialized tools into one agent workflow.
- Automate conversation summarization and information retrieval.
- Combine LLM reasoning with deterministic mathematical execution.
- Provide web-based research with source references.

## 🔮 Future Enhancements

- Support additional document formats and advanced document parsing.
- Improve multi-step agent planning and tool coordination.
- Add persistent conversation history.
- Introduce multi-agent collaboration.
- Improve streaming responses and retrieval performance.
- Add advanced document comparison and knowledge extraction.

## 👩‍💻 Author

**Ambika Ramireddy**

- GitHub: https://github.com/ambikaramireddy
- LinkedIn: https://linkedin.com/in/ambika7685

---

<p align="center">
  <b>AgentX – One Assistant. Multiple Intelligent Tools.</b>
</p>
