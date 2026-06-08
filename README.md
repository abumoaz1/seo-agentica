# 🚀 SEO-Agentica

**SEO-Agentica** is an autonomous, local multi-agent SEO audit and optimization platform. It utilizes local Large Language Models (LLMs) via Ollama to crawl websites, audit technical structures, discover semantic keyword opportunities, optimize content/schema markup, and automatically validate outputs for quality assurance.

The project features a **FastAPI backend** that streams logs using Server-Sent Events (SSE), and a **Vite + React frontend** with a real-time agent console, scoring dashboards, interactive structured JSON-LD schema editors, and search result previews.

---

## 🏗️ Architecture & Agent Flow

The platform relies on a hand-crafted, asynchronous multi-agent engine built without heavy agent frameworks, demonstrating light-weight and predictable execution:

```mermaid
graph TD
    A[Start URL Crawl] -->|httpx + bs4| B(Crawl Data)
    B --> C[DOM Auditor Agent]
    C -->|gemma3:1b| D[Semantic Strategy Agent]
    D -->|phi4-mini| E[Copywriter & Optimizer Agent]
    E -->|phi4-mini| F[Supervisor & Validator Agent]
    F -->|phi4-mini| G{Final Approval}
    G -->|Approved| H[Generate SEO Report]
    G -->|Needs Revision| E
```

1. **DOM Auditor Agent (`gemma3:1b`)**: Evaluates HTML metadata structure, calculates score categories, and lists issues.
2. **Semantic Strategy Agent (`phi4-mini`)**: Analyzes text samples for search intent, maps keyword clusters, and detects competitor semantic gaps.
3. **Copywriter Agent (`phi4-mini`)**: Rewrites titles, meta descriptions, and generates a valid JSON-LD structured schema object.
4. **Supervisor Agent (`phi4-mini`)**: Gatekeeps quality, checking length limits, syntax validity, and keyword stuffing before issuing final approval.

---

## 🖥️ Application Screenshots

Here is the interface of the **SEO-Agentica** web application in action:

### 1. Landing & URL Input
The modern glassmorphism landing page where you submit a URL to crawl and run through the AI agent pipeline.
![Landing Page](./public/images/01_hero_input.png)

### 2. Live Agent Console Terminal
Streams real-time execution logs and updates directly from the running FastAPI server using Server-Sent Events (SSE).
![Real-time Agent Console](./public/images/02_agent_terminal.png)

### 3. SEO Audit Dashboard
Displays comprehensive performance scores (structural, metadata, heading, image alt-tag, and link analysis) along with crawl metrics.
![SEO Audit Dashboard](./public/images/03_audit_dashboard.png)

### 4. Google Search Snippet Preview & JSON-LD Schema Editor
A side-by-side view showing a search engine snippet comparison (Original vs AI-Optimized) next to an interactive, fully validated JSON-LD schema markup code editor.
![Search Snippet Preview & Schema Editor](./public/images/04_seo_preview_schema.png)

### 5. SEO Action Checklist & Quality Validation Gate
An exhaustive actionable recommendations board containing detected semantic gaps, LSI keywords, and checks validated by the supervisor agent to approve the build.
![Action Checklist & Validation](./public/images/05_checklist_validation.png)

---


## 🛠️ Step-by-Step Setup Guide

Follow these steps to set up and run SEO-Agentica on your local machine.

### Step 1: Install and Configure Ollama

1. **Download Ollama**: Download and install Ollama from [ollama.com](https://ollama.com).
2. **Pull the Required Models**: Open a terminal/command prompt and download the models:
   ```bash
   # Strong reasoning & copywriting model
   ollama pull phi4-mini
   
   # Fast structural extraction model
   ollama pull gemma3:1b
   ```
3. **Verify the installation**:
   ```bash
   ollama list
   ```
   *Make sure `phi4-mini` and `gemma3:1b` appear in the output.*

---

### Step 2: Set Up the Backend (FastAPI)

The backend is built with Python 3.10+ and uses FastAPI to handle REST requests and stream live agent outputs.

1. **Navigate to the project directory**:
   ```bash
   cd c:\Users\moazk\Desktop\ai-rag-project
   ```
2. **Create and Activate a Virtual Environment**:
   * **Windows (PowerShell)**:
     ```powershell
     python -m venv .venv
     .venv\Scripts\Activate.ps1
     ```
   * **macOS/Linux**:
     ```bash
     python -m venv .venv
     source .venv/bin/activate
     ```
3. **Install Python Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Start the FastAPI Server**:
   ```bash
   uvicorn src.main:app --reload --port 8000
   ```
   *The server will start running on `http://localhost:8000`. You can visit `http://localhost:8000/api/health` to verify Ollama connectivity.*

---

### Step 3: Set Up the Frontend (Vite + React)

The frontend is a React application built with Vite and Tailwind CSS.

1. **Navigate to the frontend directory**:
   ```bash
   cd frontend
   ```
2. **Install Node Dependencies**:
   ```bash
   npm install
   ```
3. **Start the Development Server**:
   ```bash
   npm run dev
   ```
   *The frontend will run on `http://localhost:5173`. Open this URL in your web browser to access the dashboard.*

---

## 🧪 Testing and Benchmarks

The backend contains built-in benchmark scripts to evaluate model performance and output structure compliance.

### Run Model Speed Benchmark
Tests speed (tokens/sec) and wall-clock times of local models on a test prompt:
```bash
python -m src.ollama_client
```
*Results will save to `data/day1_benchmark.json`.*

### Run JSON Schema Compliance Test
Validates that LLM JSON output matches the requested Pydantic schema over multiple runs:
```bash
python -m src.structured_output
```
*Results will save to `data/day2_structured_output.json`.*

---

## 📤 Push to GitHub (Repo: `seo-agentica`)

A root-level `.gitignore` has been created to prevent configuration, virtual environments, node modules, build outputs, and local guides (e.g., interview preps, notes, templates) from being committed.

### Step-by-Step Git Initialization

To push this codebase to your newly created GitHub repository `seo-agentica`:

1. **Check Untracked Files**:
   Before staging, run:
   ```bash
   git status
   ```
   *Ensure that virtual environments (`.venv`), node modules (`node_modules`), build directories (`dist`), and unrelated guide files are omitted from the list.*

2. **Stage files**:
   ```bash
   git add .
   ```

3. **Commit the changes**:
   Use a descriptive commit message detailing the launch of the project:
   ```bash
   git commit -m "feat: initial commit for SEO-Agentica autonomous multi-agent platform"
   ```

4. **Link and Push to GitHub**:
   Replace `<your-username>` with your actual GitHub username:
   ```bash
   # Rename default branch to main
   git branch -M main

   # Add the remote repository URL
   git remote add origin https://github.com/<your-username>/seo-agentica.git

   # Push to main branch
   git push -u origin main
   ```
