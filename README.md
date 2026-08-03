# ⚡ Aether Agent - Autonomous AI Coding Assistant

> An autonomous, multi-provider AI coding agent web dashboard that scans codebases, plans architectural changes, applies targeted code modifications in real time, and renders interactive GitHub-style diff accordions.

---

## 📌 Deliverable Links & Checkpoints
* **GitHub Repository**: `[YOUR_GITHUB_REPO_URL_HERE]` *(e.g. https://github.com/your-username/aether-ai-agent)*
* **Screen Recording (2–3 mins Demo)**: `[YOUR_GOOGLE_DRIVE_LINK_HERE]` *(e.g. https://drive.google.com/file/d/your-video-id/view)*

---

## 🏗️ Architecture Overview

The system is built on a decoupled, asynchronous multi-tier architecture designed for real-time code analysis, live diff streaming, and model flexibility:

```
                  ┌─────────────────────────────────────────┐
                  │       Frontend Web Dashboard (UI)       │
                  │   Vanilla HTML5 / Modern CSS / JS       │
                  └────────────────────┬────────────────────┘
                                       │ (WebSocket /api/ws)
                                       ▼
                  ┌─────────────────────────────────────────┐
                  │       FastAPI ASGI Web Server           │
                  │        (Asynchronous Event Loop)        │
                  └────────────────────┬────────────────────┘
                                       │
                ┌──────────────────────┴──────────────────────┐
                ▼                                             ▼
  ┌───────────────────────────┐                 ┌───────────────────────────┐
  │   Agent Execution Engine  │                 │    Multi-Provider Client  │
  │  - Workspace Scanner      │◄───────────────►│  - Google Gemini 2.5 Pro  │
  │  - Search/Replace Engine  │                 │  - OpenAI / Anthropic     │
  │  - File Path Mapper       │                 │  - Puter.js Grok (Free)   │
  └───────────────────────────┘                 └───────────────────────────┘
```

### Key Components:
1. **Frontend Dashboard (`static/index.html`)**:
   - Built with modern Vanilla CSS (Dark mode, Glassmorphism, smooth animations).
   - Features real-time status trackers, live console logging, markdown plan rendering, and single-open interactive diff accordions.
   - Includes client-side session warmup for **Puter.js** to enable 100% free, keyless Grok AI access.
2. **FastAPI Server (`server.py`)**:
   - Asynchronous Python web server hosting the static UI and managing WebSocket connections (`/api/ws`).
   - Spawns background worker threads for agent execution so the UI thread remains completely unblocked.
3. **Agent Core (`agent_core.py`)**:
   - **`LLMClient`**: Unified interface supporting Google Gemini (`gemini-2.5-pro`, `gemini-2.0-flash`), Puter Grok, xAI Grok, OpenAI (`gpt-4o-mini`), and Anthropic (`claude-3-5-haiku`). Includes smart 429 rate-limit exponential backoff and quota recovery.
   - **`AgentEngine`**: Orchestrates the 4-phase execution pipeline, safe file writes, search-replace parsing, and live event broadcasting.

---

## 🔄 Agent Workflow

The agent executes tasks through a structured 4-phase pipeline:

```
  1. Explore ────────► 2. Plan ────────► 3. Execute ────────► 4. Summarize
  (Directory scan     (Architectural      (Targeted edits      (Grounded report
   & file mapping)     plan generation)    & live diffs)        & test guide)
```

1. **Phase 1: Exploration & Mapping**
   - Recursively lists all repository files excluding binary/vendor assets (`node_modules`, `.git`).
   - Inspects key entry point configs (`package.json`, `server.js`, `README.md`).
   - Sends file structure to LLM to select target files for inspection.
2. **Phase 2: Architectural Planning**
   - Reads full contents of selected files.
   - Requests the LLM to design an Execution Plan with strategy, component impact, and specific modifications.
   - Broadcasts rendered Markdown plan live to the **Execution Plan** tab.
3. **Phase 3: Targeted Code Execution & Live Diffs**
   - For each target file, generates search-and-replace blocks (`<<<<<<< ORIGINAL ... ======= ... >>>>>>> MODIFIED`) or codeblocks.
   - Performs disk writes immediately to actual repository files.
   - Broadcasts unified line-by-line diff payloads over WebSockets, appending collapsible cards live to the **Code Changes** tab.
4. **Phase 4: Implementation Summary**
   - Receives the exact list of modified disk files to eliminate hallucinations.
   - Generates a final summary detailing changes made, affected files, and instructions to run/test.

---

## 🔍 How the Repository is Explored

1. **Directory Tree Indexing**: The agent scans the root directory, ignoring `node_modules`, `.git`, lockfiles, and images.
2. **Entrypoint Context Extraction**: Automatically reads manifest files (`package.json`, `server.js`, `app.js`) to provide initial framework context (Express, MongoDB, etc.).
3. **LLM Path Resolution & Fallback**:
   - The LLM selects target business logic files (e.g. controllers, models, routes).
   - **Hallucination Prevention**: If the LLM returns non-existent paths, `agent_core.py` performs fuzzy basename mapping (e.g. mapping `note.py` ➔ `app/models/note.model.js`). If no matches exist, it automatically falls back to all project `.js` files.

---

## ⚙️ Assumptions & Trade-Offs

| Decision / Feature | Rationale & Trade-off |
| :--- | :--- |
| **Self-Contained Line Diff Renderer** | Avoided heavy external CDN JS bundles that risk `404` load failures. Implemented a zero-dependency, ultra-fast inline diff renderer directly in `index.html`. |
| **Single-Open Accordion UI** | When modifying multiple files, showing all diffs expanded simultaneously creates visual clutter. Implemented single-open accordion toggles to keep UI clean. |
| **Client-Side Auth Warmup (Puter.js)** | Allows 100% free, keyless Grok usage by leveraging guest tokens via `window.puter.ai.chat()`, avoiding pre-paid API credit requirements. |
| **Smart 429 Rate Limit Recovery** | Google AI Studio free tier keys hit strict per-minute quota limits. The agent automatically detects 429s, streams pause progress logs to the user, and retries gracefully without crashing. |
| **Non-Destructive Disk Edits** | Edits modify actual disk files for instant IDE sync, but do not execute `git commit` automatically, allowing users full review control before committing. |

---

## 🚀 Quick Start & How to Run

### 1. Install Dependencies
```bash
cd ai_agent
pip install fastapi uvicorn httpx pydantic
```

### 2. Configure Environment (Optional)
Create or edit `ai_agent/.env`:
```env
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
```
*(Note: You can also choose `Puter Grok (Free - Keyless)` on the dashboard without entering any API key!)*

### 3. Run Server
```bash
python server.py
```

### 4. Open Dashboard
Open **`http://localhost:8000`** in your browser (`Ctrl + F5`).
- Set Workspace Directory to `../node-easy-notes-app`
- Type your feature instruction (e.g., *"Improve the application so users can better organise and search their notes."*)
- Select your provider and click **Launch Agent**!
