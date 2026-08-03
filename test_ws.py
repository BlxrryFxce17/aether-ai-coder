import asyncio
import json
import websockets

async def test_websocket():
    url = "ws://127.0.0.1:8000/api/ws"
    payload = {
        "workspacePath": "../node-easy-notes-app",
        "userPrompt": "Improve the application so users can better organise and search their notes.",
        "provider": "gemini",
        "apiKey": "", # Will use .env loaded key
        "modelName": None
    }
    
    print(f"Connecting to {url}...")
    try:
        async with websockets.connect(url) as websocket:
            print("Connected! Sending payload...")
            await websocket.send(json.dumps(payload))
            
            print("Payload sent. Waiting for events...")
            while True:
                try:
                    message = await websocket.recv()
                    data = json.loads(message)
                    phase = data.get("phase")
                    status = data.get("status")
                    detail = data.get("detail")
                    
                    if phase == "ping":
                        continue
                        
                    print(f"[{phase.upper()}] ({status}): {detail[:120]}")
                    
                    if phase == "complete" or phase == "error":
                        break
                except websockets.exceptions.ConnectionClosed:
                    print("Connection closed by server.")
                    break
    except Exception as e:
        print(f"Error during WebSocket connection: {e}")

if __name__ == "__main__":
    asyncio.run(test_websocket())
