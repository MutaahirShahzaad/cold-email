import json
import asyncio
import threading
import os
import shutil
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request, UploadFile, File
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse
import main as outreach_logic
from sheets_handler import extract_sheet_id
import config_handler

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# Live state
class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            await connection.send_json(message)

manager = ConnectionManager()
current_source = {"type": "sheets", "value": None}  # value can be ID or file path
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Background runner
running_task = None

def sync_callback(event):
    # This runs in the worker thread
    asyncio.run_coroutine_threadsafe(outreach_queue.put(event), main_loop)

# Refined Background logic
outreach_queue = asyncio.Queue()

@app.on_event("startup")
async def startup_event():
    global main_loop
    main_loop = asyncio.get_running_loop()
    asyncio.create_task(broadcast_queue_events())

async def broadcast_queue_events():
    while True:
        event = await outreach_queue.get()
        await manager.broadcast(event)

@app.get("/", response_class=HTMLResponse)
async def get_dashboard(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/upload-excel")
async def upload_excel(file: UploadFile = File(...)):
    global current_source
    if not file.filename.endswith((".xlsx", ".xls", ".csv")):
        return JSONResponse({"error": "Invalid file type"}, status_code=400)
    
    file_path = os.path.join(UPLOAD_DIR, file.filename).replace("\\", "/")
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Save to config
    config_handler.add_excel(file_path, file.filename)
    
    current_source = {"type": "excel", "value": file_path}
    await manager.broadcast({"type": "sources_list", "data": config_handler.load_config()})
    await manager.broadcast({"type": "log", "message": f"📁 Excel file uploaded: {file.filename}", "level": "success"})
    return {"filename": file.filename}

# Global state for stopping background tasks
current_stop_event = None

# Global state for email approval workflow
pending_email = None  # Stores email data waiting for approval
approval_event = threading.Event()  # Signals when user makes a decision
approval_decision = None  # "accept" or "deny"

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    global current_source, current_stop_event, pending_email, approval_event, approval_decision
    await manager.connect(websocket)

    # Send initial sources
    await websocket.send_json({"type": "sources_list", "data": config_handler.load_config()})

    try:
        while True:
            data = await websocket.receive_text()
            try:
                payload = json.loads(data)
                action = payload.get("action")

                if action == "start":
                    try:
                        batch_size = int(payload.get("batch_size", 0) or 0)
                        mode = payload.get("mode", "all")
                        if mode not in ("all", "replies", "value"):
                            mode = "all"
                    except (ValueError, TypeError):
                        batch_size = 0
                        mode = "all"

                    if not current_source.get("value"):
                        await websocket.send_json({"type": "log", "message": "⚠️ Select a data source first.", "level": "error"})
                        await manager.broadcast({"type": "finished"}) # Reset button
                        continue

                    # Create a new stop event for this run
                    current_stop_event = threading.Event()

                    msg = f"🚀 Starting {mode} run (batch={batch_size if batch_size > 0 else 'ALL'})..."
                    
                    # Set up email approval callback
                    def email_approval_callback(data):
                        """Callback to send email preview to WebSocket."""
                        import asyncio
                        asyncio.run(manager.broadcast(data))
                    
                    outreach_logic.set_email_approval_callback(email_approval_callback)
                    
                    # Import approval handlers
                    from main import handle_email_approval, handle_email_denial
                    
                    threading.Thread(
                        target=outreach_logic.main,
                        args=(sync_callback, batch_size, current_source["type"], current_source["value"], mode, current_stop_event, True),  # require_approval=True
                        daemon=True
                    ).start()
                    await manager.broadcast({"type": "log", "message": msg, "level": "info"})
                    await manager.broadcast({"type": "status", "status": "processing"})

                elif action == "stop":
                    if current_stop_event:
                        current_stop_event.set()
                        await manager.broadcast({"type": "log", "message": "🛑 Stop signal sent. Please wait for current step to finish.", "level": "warning"})
                    else:
                        await websocket.send_json({"type": "log", "message": "ℹ️ No process is currently running.", "level": "info"})

                elif action == "approve_email":
                    # User accepted the email
                    from main import handle_email_approval
                    handle_email_approval()
                    await manager.broadcast({"type": "log", "message": "✅ Email approved. Sending now...", "level": "success"})

                elif action == "deny_email":
                    # User denied the email, regenerate
                    from main import handle_email_denial
                    handle_email_denial()
                    await manager.broadcast({"type": "log", "message": "🔄 Regenerating email...", "level": "warning"})

                elif action == "add_sheet":
                    url = payload.get("url", "").strip()
                    if not url: continue
                    sheet_id = extract_sheet_id(url)
                    config_handler.add_sheet(url, sheet_id)
                    await manager.broadcast({"type": "sources_list", "data": config_handler.load_config()})
                    await manager.broadcast({"type": "log", "message": f"🔗 Sheet added: {sheet_id}", "level": "success"})
                
                elif action == "remove_source":
                    stype = payload.get("source_type")
                    ident = payload.get("identifier")
                    config_handler.remove_source(stype, ident)
                    await manager.broadcast({"type": "sources_list", "data": config_handler.load_config()})
                    await manager.broadcast({"type": "log", "message": f"🗑️ {stype.title()} source removed.", "level": "warning"})

                elif action == "select_source":
                    stype = payload.get("source_type")
                    val = payload.get("value")
                    current_source = {"type": stype, "value": val}
                    await manager.broadcast({"type": "log", "message": f"🎯 Active source changed: {val}", "level": "info"})
                    await manager.broadcast({"type": "active_source", "type": stype, "value": val})

            except Exception as e:
                await manager.broadcast({"type": "log", "message": f"⚠️ Action Error: {str(e)}", "level": "error"})
                await manager.broadcast({"type": "finished"})
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.get("/api/mcp-status")
async def get_mcp_status():
    """
    Check if MCP components are properly configured.
    """
    tavily_key = os.getenv("TAVILY_API_KEY")
    mcp_installed = False
    try:
        import mcp
        mcp_installed = True
    except ImportError:
        pass
        
    return {
        "mcp_installed": mcp_installed,
        "tavily_mcp_ready": bool(tavily_key),
        "server_path": os.path.abspath("mcp_server.py").replace("\\", "/"),
        "protocol": "Model Context Protocol v1.0"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

