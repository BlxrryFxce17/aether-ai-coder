<div align="center">
  <h1>Aether Agent</h1>
  <p>A local AI coding dashboard that explores a workspace, proposes a plan, applies file edits, and streams the resulting diffs for review.</p>
  <p>
    <a href="#getting-started"><img src="https://img.shields.io/badge/Run_Locally-2563EB?style=for-the-badge" alt="Run Locally" /></a>
    <a href="#how-it-works"><img src="https://img.shields.io/badge/How_It_Works-24292F?style=for-the-badge" alt="How It Works" /></a>
    <a href="static/index.html"><img src="https://img.shields.io/badge/Dashboard_Source-2D8659?style=for-the-badge&amp;logo=github&amp;logoColor=white" alt="Dashboard Source" /></a>
  </p>
  <p>
    <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&amp;logo=python&amp;logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&amp;logo=fastapi&amp;logoColor=white" alt="FastAPI" />
    <img src="https://img.shields.io/badge/WebSockets-444B60?style=for-the-badge" alt="WebSockets" />
    <img src="https://img.shields.io/badge/JavaScript-7C6500?style=for-the-badge&amp;logo=javascript&amp;logoColor=white" alt="JavaScript" />
  </p>
</div>

---

## Features

- **Workspace exploration:** maps project files and reads selected files to build context for a request.
- **Plan and progress views:** shows the proposed plan and phase-by-phase activity as the agent runs.
- **Interactive diffs:** displays generated file changes in collapsible, GitHub-style diff cards.
- **Multiple model providers:** the dashboard offers Gemini, OpenAI, Anthropic, xAI, and a Puter-backed option. Access and quotas depend on the provider.
- **Review after edits:** changes are written to disk but not committed automatically.

## Getting Started

Use a disposable copy or clean Git branch of a codebase you own. Do not point the agent at a folder containing credentials or private files you would not send to the selected model provider.

```sh
git clone https://github.com/BlxrryFxce17/aether-ai-coder.git
cd aether-ai-coder
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn server:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000**. Set a test workspace, select a provider, and try a small change such as renaming a heading in a sample page. Configure your provider key through the dashboard or in a local, untracked `.env` (for example, `GEMINI_API_KEY` or `OPENAI_API_KEY`). Review the on-screen diff and run `git diff` in the test workspace before keeping the change.

## How It Works

1. **Explore**: scan the workspace and select relevant source files.
2. **Plan**: stream the proposed changes to the dashboard.
3. **Apply**: write generated edits to files and stream their diffs over WebSocket.
4. **Summarize**: list the files changed and suggest ways to verify the result.

| Component | Responsibility |
| --- | --- |
| [static/index.html](static/index.html) | Browser dashboard, provider controls, and diff rendering |
| [server.py](server.py) | FastAPI app, static hosting, and WebSocket events |
| [agent_core.py](agent_core.py) | Provider requests, planning, workspace edits, and summary |

## Limitations

This is a local prototype. The browser plan is not a separate approval gate: generated edits can be written during a run. Check every change, use version control, and do not expose the server publicly. Model limits and availability can affect runs.
