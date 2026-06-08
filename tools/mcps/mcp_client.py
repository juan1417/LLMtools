import asyncio
import json
from typing import Any, Dict, List, Optional

class MCPClient:
    def __init__(self, server_command: str, server_args: List[str]):
        self.server_command = server_command
        self.server_args = server_args or []
        self.process: Optional[asyncio.subprocess.Process] = None
        self.request_id = 1

    async def start(self):
        self.process = await asyncio.create_subprocess_exec(
            self.server_command,
            *self.server_args,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )

    async def stop(self):
        if self.process:
            self.process.terminate()
            await self.process.wait()

    async def send_request(self, method: str, params: Optional[Dict[str, Any]] = None) -> Any:
        if not self.process or self.process.stdin is None:
            raise RuntimeError("MCP Client no está iniciado.")

        request = {
            "jsonrpc": "2.0",
            "id": self.request_id,
            "method": method,
            "params": params or {}
        }
        
        self.request_id += 1
        message = json.dumps(request) + "\n"
        self.process.stdin.write(message.encode("utf-8"))
        await self.process.stdin.drain()

        if self.process.stdout is None:
            raise RuntimeError("stdout no está disponible")
            
        response_line = await self.process.stdout.readline()
        if response_line:
            return json.loads(response_line.decode("utf-8"))
        return None

    async def list_tools(self) -> List[Dict[str, Any]]:
        response = await self.send_request("tools/list")
        if response and "result" in response:
            return response["result"].get("tools", [])
        return []

    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        response = await self.send_request("tools/call", {
            "name": tool_name,
            "arguments": arguments
        })
        if response and "result" in response:
            return response["result"]
        return {"error": "Fallo en la llamada MCP", "raw": response}