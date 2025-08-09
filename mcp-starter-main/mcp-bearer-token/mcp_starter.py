import uvicorn
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json

app = FastAPI()

# Critical CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["POST"],
    allow_headers=["*"],
)

TOKEN = "test"  # Must match what you use in Puch AI
MY_NUMBER = "918652884230"  # Your WhatsApp number with country code

class JSONRPCRequest(BaseModel):
    jsonrpc: str = "2.0"
    method: str
    params: dict = {}
    id: int

@app.post("/mcp")
async def handle_mcp(request: Request):
    try:
        # Get raw body to handle Puch's exact format
        body_bytes = await request.body()
        data = json.loads(body_bytes.decode())
        
        # Handle null params case
        if "params" in data and data["params"] is None:
            data["params"] = {}
            
        req = JSONRPCRequest(**data)

        # Validate endpoint
        if req.method == "validate":
            auth = request.headers.get("authorization", "")
            if not auth.startswith("Bearer "):
                raise HTTPException(status_code=401)
            
            if auth.split(" ")[1] != TOKEN:
                raise HTTPException(status_code=403)
            
            return JSONResponse({
                "jsonrpc": "2.0",
                "result": MY_NUMBER,
                "id": req.id
            })

        raise HTTPException(status_code=404)

    except Exception as e:
        return JSONResponse(
            status_code=400,
            content={
                "jsonrpc": "2.0",
                "error": {
                    "code": -32600,
                    "message": "Invalid Request"
                },
                "id": None
            }
        )

if __name__ == "__main__":
    print("🚀 Server ready at http://0.0.0.0:8086/mcp")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8086,
        timeout_keep_alive=60,
        access_log=True
    )