import os
import re
import json
import httpx
from typing import Callable, Dict, List, Optional

# Load environment variables from .env if present
env_path = os.path.join(os.path.dirname(__file__), ".env")
if os.path.exists(env_path):
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                os.environ[key.strip()] = val.strip()


class LLMClient:
    def __init__(self, provider: str, api_key: str, model_name: Optional[str] = None, log_callback: Optional[Callable] = None):
        self.provider = provider.lower()
        self.api_key = api_key or os.environ.get(f"{self.provider.upper()}_API_KEY", "") or os.environ.get("XAI_API_KEY", "")
        self.model_name = model_name
        self.log_callback = log_callback

        # Default model mapping
        if not self.model_name:
            if self.provider == "openai":
                self.model_name = "gpt-4o-mini"
            elif self.provider == "grok":
                self.model_name = "grok-2-1212"
            elif self.provider == "puter-grok":
                self.model_name = "x-ai/grok-4-1-fast"
            elif self.provider == "anthropic":
                self.model_name = "claude-3-5-haiku-20241022"
            else:
                self.model_name = "gemini-2.5-pro"

    def chat_completion(self, system_instruction: str, user_prompt: str) -> str:
        import time
        max_retries = 4
        base_delay = 3.0

        if self.provider == "openai":
            # Pacing sleep to prevent rate limits
            time.sleep(5)
            url = "https://api.openai.com/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": self.model_name,
                "messages": [
                    {"role": "system", "content": system_instruction},
                    {"role": "user", "content": user_prompt}
                ]
            }
            for attempt in range(max_retries):
                try:
                    response = httpx.post(url, headers=headers, json=payload, timeout=60.0)
                    response.raise_for_status()
                    return response.json()["choices"][0]["message"]["content"]
                except httpx.HTTPStatusError as e:
                    if e.response.status_code == 429 and attempt < max_retries - 1:
                        time.sleep(base_delay * (2 ** attempt))
                        continue
                    raise RuntimeError(f"OpenAI API error: {str(e)}")
                except Exception as e:
                    if attempt < max_retries - 1:
                        time.sleep(base_delay * (2 ** attempt))
                        continue
                    raise RuntimeError(f"OpenAI API error: {str(e)}")

        elif self.provider == "grok":
            # Pacing sleep to prevent rate limits
            time.sleep(5)
            url = "https://api.x.ai/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": self.model_name,
                "messages": [
                    {"role": "system", "content": system_instruction},
                    {"role": "user", "content": user_prompt}
                ]
            }
            for attempt in range(max_retries):
                try:
                    response = httpx.post(url, headers=headers, json=payload, timeout=60.0)
                    response.raise_for_status()
                    return response.json()["choices"][0]["message"]["content"]
                except httpx.HTTPStatusError as e:
                    if e.response.status_code == 429 and attempt < max_retries - 1:
                        time.sleep(base_delay * (2 ** attempt))
                        continue
                    raise RuntimeError(f"xAI Grok API error: {str(e)}")
                except Exception as e:
                    if attempt < max_retries - 1:
                        time.sleep(base_delay * (2 ** attempt))
                        continue
                    raise RuntimeError(f"xAI Grok API error: {str(e)}")

        elif self.provider == "puter-grok":
            time.sleep(2)
            url = "https://api.puter.com/drivers/call"
            headers = {"Content-Type": "text/plain;actually=json"}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            model = self.model_name or "x-ai/grok-4-1-fast"
            payload = {
                "interface": "puter-chat-completion",
                "driver": "ai-chat",
                "method": "complete",
                "args": {
                    "messages": [
                        {"role": "system", "content": system_instruction},
                        {"role": "user", "content": user_prompt}
                    ],
                    "model": model
                }
            }
            if self.api_key:
                payload["auth_token"] = self.api_key

            for attempt in range(max_retries):
                try:
                    response = httpx.post(url, headers=headers, json=payload, timeout=60.0)
                    response.raise_for_status()
                    res_json = response.json()
                    res_obj = res_json.get("result", res_json)
                    if isinstance(res_obj, dict):
                        if "message" in res_obj and isinstance(res_obj["message"], dict):
                            return res_obj["message"].get("content", "")
                        if "text" in res_obj:
                            return res_obj["text"]
                        if "content" in res_obj:
                            return res_obj["content"]
                    elif isinstance(res_obj, str):
                        return res_obj
                    return json.dumps(res_json)
                except httpx.HTTPStatusError as e:
                    if e.response.status_code == 429 and attempt < max_retries - 1:
                        time.sleep(base_delay * (2 ** attempt))
                        continue
                    raise RuntimeError(f"Puter Grok API error: {str(e)}")
                except Exception as e:
                    if attempt < max_retries - 1:
                        time.sleep(base_delay * (2 ** attempt))
                        continue
                    raise RuntimeError(f"Puter Grok API error: {str(e)}")

        elif self.provider == "anthropic":
            # Pacing sleep to prevent rate limits
            time.sleep(5)
            url = "https://api.anthropic.com/v1/messages"
            headers = {
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json"
            }
            payload = {
                "model": self.model_name,
                "system": system_instruction,
                "max_tokens": 4096,
                "messages": [
                    {"role": "user", "content": user_prompt}
                ]
            }
            for attempt in range(max_retries):
                try:
                    response = httpx.post(url, headers=headers, json=payload, timeout=60.0)
                    response.raise_for_status()
                    return response.json()["content"][0]["text"]
                except httpx.HTTPStatusError as e:
                    if e.response.status_code == 429 and attempt < max_retries - 1:
                        time.sleep(base_delay * (2 ** attempt))
                        continue
                    raise RuntimeError(f"Anthropic API error: {str(e)}")
                except Exception as e:
                    if attempt < max_retries - 1:
                        time.sleep(base_delay * (2 ** attempt))
                        continue
                    raise RuntimeError(f"Anthropic API error: {str(e)}")

        else:  # default to gemini
            time.sleep(1)
            target_model = self.model_name or "gemini-2.5-pro"
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{target_model}:generateContent?key={self.api_key}"
            headers = {"Content-Type": "application/json"}
            payload = {
                "contents": [{"role": "user", "parts": [{"text": f"System Instruction: {system_instruction}\n\nUser Request: {user_prompt}"}]}],
                "generationConfig": {"temperature": 0.2}
            }
            
            for attempt in range(max_retries):
                try:
                    response = httpx.post(url, headers=headers, json=payload, timeout=60.0)
                    response.raise_for_status()
                    res_data = response.json()
                    return res_data["candidates"][0]["content"]["parts"][0]["text"]
                except httpx.HTTPStatusError as e:
                    if e.response.status_code == 429 and attempt < max_retries - 1:
                        msg = f"Gemini API rate limit reached (429). Retrying in 10s (attempt {attempt+1}/{max_retries})..."
                        if self.log_callback:
                            self.log_callback("explore", "running", msg)
                        time.sleep(10)
                        continue
                    raise RuntimeError(f"Gemini API error: {str(e)}")
                except Exception as e:
                    if attempt < max_retries - 1:
                        time.sleep(3)
                        continue
                    raise RuntimeError(f"Gemini API error: {str(e)}")


class AgentEngine:
    def __init__(self, workspace_path: str, llm_client: LLMClient, log_callback: Callable[[str, str, str], None]):
        self.workspace_path = os.path.abspath(workspace_path)
        self.llm = llm_client
        self.log_callback = log_callback

    def log(self, phase: str, status: str, detail: str):
        self.log_callback(phase, status, detail)

    def list_files(self) -> List[str]:
        exclude_dirs = {".git", "node_modules", ".sixth", "__pycache__", "venv", ".venv"}
        exclude_exts = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".pdf", ".zip", ".docx"}
        
        file_list = []
        for root, dirs, files in os.walk(self.workspace_path):
            # Prune directory search
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext not in exclude_exts:
                    rel_path = os.path.relpath(os.path.join(root, file), self.workspace_path)
                    file_list.append(rel_path.replace("\\", "/"))
        return file_list

    def read_file(self, rel_path: str) -> str:
        abs_path = os.path.join(self.workspace_path, rel_path)
        with open(abs_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()

    def write_file(self, rel_path: str, content: str):
        abs_path = os.path.join(self.workspace_path, rel_path)
        os.makedirs(os.path.dirname(abs_path), exist_ok=True)
        with open(abs_path, 'w', encoding='utf-8') as f:
            f.write(content)

    def apply_search_replace(self, file_path: str, original_content: str, blocks: List[tuple]) -> str:
        content = original_content
        for orig, mod in blocks:
            # Clean whitespaces for matching
            orig_stripped = orig.strip()
            if not orig_stripped:
                # Append mode if orig is empty
                content += "\n" + mod
                continue
            
            # Simple direct replacement
            if orig in content:
                content = content.replace(orig, mod, 1)
            else:
                # Try finding with flexible line endings or spaces
                # Escape special chars but keep spaces flexible
                pattern = re.escape(orig_stripped)
                pattern = re.sub(r'\\\s+', r'\\s+', pattern)
                match = re.search(pattern, content)
                if match:
                    content = content[:match.start()] + mod + content[match.end():]
                else:
                    self.log("execution", "warning", f"Failed to match block in {file_path}. Applying fallback replace.")
                    # Direct strip comparison fallback
                    lines = content.splitlines()
                    orig_lines = orig.splitlines()
                    found = False
                    for i in range(len(lines) - len(orig_lines) + 1):
                        slice_lines = [l.strip() for l in lines[i:i+len(orig_lines)]]
                        target_lines = [l.strip() for l in orig_lines]
                        if slice_lines == target_lines:
                            # Reconstruct with mod
                            lines[i:i+len(orig_lines)] = mod.splitlines()
                            content = "\n".join(lines)
                            found = True
                            break
                    if not found:
                        # Append as last resort
                        content += "\n" + mod
        return content

    def run(self, user_request: str):
        self.log("explore", "running", "Scanning workspace directory...")
        files = self.list_files()
        self.log("explore", "running", f"Found {len(files)} source files. Analyzing codebase structure...")
        
        # Build file map overview for LLM
        file_structure = "\n".join(f"- {f}" for f in files)
        
        # Read critical config files if they exist
        key_files = ["package.json", "server.js", "README.md", "Readme.md"]
        read_contents = {}
        for kf in key_files:
            matching = [f for f in files if f.lower() == kf.lower()]
            if matching:
                path = matching[0]
                content = self.read_file(path)
                # Keep snippet or whole file depending on size
                read_contents[path] = content[:3000] # Cap to avoid token explosion
        
        # Let LLM select relevant files to inspect
        exploration_prompt = f"""You are an expert AI Coding Agent. Your task is to analyze the file structure and read key entry points of this repository to decide which files are relevant to the user request.

Workspace files:
{file_structure}

Key entry point files contents:
{json.dumps(read_contents, indent=2)}

User Request: "{user_request}"

Respond in JSON format with a list of file paths that you need to read fully to understand the business logic and implement this feature.
Example response:
{{
  "relevant_files": ["app/controllers/note.controller.js", "app/models/note.model.js"]
}}
"""
        self.log("explore", "running", "Requesting LLM to identify relevant files...")
        exploration_res = self.llm.chat_completion(
            "You are an AI coding assistant. You must respond ONLY with a valid JSON object.",
            exploration_prompt
        )
        
        try:
            # Parse json safely
            parsed_files = json.loads(cleaned_res).get("relevant_files", [])
            # Filter & map to actual workspace files
            mapped_files = []
            for rf in parsed_files:
                if rf in files:
                    mapped_files.append(rf)
                else:
                    # Match by basename (e.g. note.model.js vs note.py)
                    for wf in files:
                        if os.path.basename(rf).lower().replace('.py', '').replace('.jsx', '') in os.path.basename(wf).lower():
                            mapped_files.append(wf)
                            break
            relevant_files = list(dict.fromkeys(mapped_files))
            if not relevant_files:
                relevant_files = [f for f in files if "controller" in f or "model" in f or "route" in f or f.endswith(".js")]
        except Exception:
            relevant_files = [f for f in files if "controller" in f or "model" in f or "route" in f or f.endswith(".js")]
            
        self.log("explore", "done", f"Identified relevant files: {', '.join(relevant_files)}")
        
        # Read relevant files content
        file_contents = {}
        for rf in relevant_files:
            if rf in files:
                file_contents[rf] = self.read_file(rf)
                self.log("explore", "running", f"Read content of {rf}")

        # Planning Phase
        self.log("plan", "running", "Creating execution plan...")
        planning_prompt = f"""You are planning code changes for the repository.
User request: "{user_request}"

Here are the relevant files and their contents:
{json.dumps(file_contents, indent=2)}

Please write an Execution Plan. The plan should describe:
1. What components we are modifying.
2. The exact strategy (e.g., adding tags field to NoteSchema, adding search querying filter to Note.find, adding tags field during update/create).
3. The files to modify.

Respond in markdown format. Start directly with the title '# Execution Plan'.
"""
        plan_markdown = self.llm.chat_completion(
            "You are a Senior Software Architect.",
            planning_prompt
        )
        self.log("plan", "done", plan_markdown)

        # Execution Phase
        self.log("execute", "running", "Executing plan and writing changes...")
        
        # For each file to modify, call LLM to generate search-and-replace blocks
        modified_files_list = []
        for rel_path, orig_content in file_contents.items():
            self.log("execute", "running", f"Generating changes for {rel_path}...")
            
            modification_prompt = f"""You are modifying the file '{rel_path}' to satisfy the user request:
"{user_request}"

Here is the current content of the file '{rel_path}':
```javascript
{orig_content}
```

Please respond with search-and-replace blocks for the edits. Each block must use the exact format:
<<<<<<< ORIGINAL
[exact block of code from current file]
=======
[replacement code]
>>>>>>> MODIFIED

You can write multiple search-and-replace blocks. Keep comments intact.
"""
            mod_res = self.llm.chat_completion(
                "You are an expert programmer. Output only code diff blocks in the specified search-and-replace format.",
                modification_prompt
            )
            
            # Parse search-replace blocks (with flexible whitespace/formatting)
            block_pattern = r'<<<<<<<\s*ORIGINAL[^\n]*\n(.*?)=======\n(.*?)>>>>>>>\s*MODIFIED'
            blocks = re.findall(block_pattern, mod_res, re.DOTALL)
            
            new_content = None
            if blocks:
                self.log("execute", "running", f"Found {len(blocks)} modifications for {rel_path}. Applying...")
                new_content = self.apply_search_replace(rel_path, orig_content, blocks)
            else:
                # Fallback: Extract code block from markdown code fences if LLM provided full code replacement
                code_match = re.search(r'```(?:javascript|js|node|json)?\n(.*?)```', mod_res, re.DOTALL)
                if code_match:
                    extracted = code_match.group(1).strip()
                    if extracted and len(extracted) > 10:
                        new_content = extracted

            if new_content and new_content != orig_content:
                self.write_file(rel_path, new_content)
                modified_files_list.append(rel_path)
                # Create git-style diff for frontend UI
                self.log("execute", "diff", json.dumps({
                    "file": rel_path,
                    "original": orig_content,
                    "modified": new_content
                }))
            else:
                self.log("execute", "warning", f"No modifications generated or applied for {rel_path}")

        # Summary Phase
        self.log("summary", "running", "Creating final summary...")
        summary_prompt = f"""Summarize the changes you made to this Node.js repository.
User request was: "{user_request}"

Files modified:
{json.dumps(modified_files_list, indent=2)}

Explain:
1. What was implemented.
2. The exact files modified from the list above (do NOT hallucinate Python or React files).
3. How to run/test the changes (`npm start` and test endpoints).

Respond in markdown format. Start directly with the title '# Final Implementation Summary'.
"""
        summary_markdown = self.llm.chat_completion(
            "You are a technical writer summarizing code achievements.",
            summary_prompt
        )
        self.log("summary", "done", summary_markdown)
