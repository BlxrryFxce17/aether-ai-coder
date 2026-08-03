import os
import json
import asyncio
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from agent_core import AgentEngine, LLMClient

app = FastAPI(title="NovaCoder Agent Server")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AgentRunRequest(BaseModel):
    workspacePath: str
    userPrompt: str
    provider: str
    apiKey: str
    modelName: Optional[str] = None

# Global references
main_loop = None
event_queue = asyncio.Queue()

def log_callback(phase: str, status: str, detail: str):
    global main_loop
    event = {
        "phase": phase,
        "status": status,
        "detail": detail
    }
    if main_loop and main_loop.is_running():
        main_loop.call_soon_threadsafe(event_queue.put_nowait, event)
    else:
        print(f"[{phase}] {status}: {detail}")

def run_agent_in_thread(request_data: AgentRunRequest):
    # Setup LLM client
    llm = LLMClient(
        provider=request_data.provider,
        api_key=request_data.apiKey,
        model_name=request_data.modelName,
        log_callback=log_callback
    )
    
    # Instantiate engine
    engine = AgentEngine(
        workspace_path=request_data.workspacePath,
        llm_client=llm,
        log_callback=log_callback
    )
    
    try:
        engine.run(request_data.userPrompt)
    except Exception as e:
        log_callback("error", "failed", str(e))
    finally:
        log_callback("complete", "done", "Execution finished.")

@app.websocket("/api/ws")
async def websocket_endpoint(websocket: WebSocket):
    global main_loop
    await websocket.accept()
    main_loop = asyncio.get_running_loop()
    
    # Clear the queue
    while not event_queue.empty():
        try:
            event_queue.get_nowait()
        except asyncio.QueueEmpty:
            break
            
    # Task to forward queue events to websocket
    async def forward_events():
        try:
            while True:
                event = await event_queue.get()
                await websocket.send_json(event)
                event_queue.task_done()
                if event.get("phase") == "complete" or event.get("phase") == "error":
                    break
        except Exception as e:
            print(f"Event forwarder error: {e}")

    forward_task = asyncio.create_task(forward_events())
    
    try:
        # Receive configuration from frontend
        data = await websocket.receive_text()
        req_json = json.loads(data)
        req = AgentRunRequest(**req_json)
        
        # Start agent run in background thread
        import threading
        thread = threading.Thread(target=run_agent_in_thread, args=(req,))
        thread.start()
        
        # Wait for thread and forwarder task to complete
        while thread.is_alive() or not forward_task.done():
            await asyncio.sleep(0.2)
            
    except WebSocketDisconnect:
        print("WebSocket disconnected")
    except Exception as e:
        print(f"WebSocket error: {e}")
        try:
            await websocket.send_json({"phase": "error", "status": "failed", "detail": str(e)})
        except:
            pass
    finally:
        if not forward_task.done():
            forward_task.cancel()

# Serve Frontend static files
static_dir = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(static_dir, exist_ok=True)
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
