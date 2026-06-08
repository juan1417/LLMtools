import asyncio
from typing import Any, Dict
from tools.base import BaseTool

class RunTerminalTool(BaseTool):
    name = "run_terminal"
    description = "Ejecuta un comando en la terminal del sistema operativo. Usar con precaución."
    parameters = {
        "type": "object",
        "properties": {
            "command": {"type": "string", "description": "El comando de terminal a ejecutar."}
        },
        "required": ["command"]
    }

    async def execute(self, **kwargs) -> Any:
        command = kwargs.get("command")
        if not command:
            return {"error": "El parámetro 'command' es requerido"}
        
        try:
            proc = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=30.0)
            
            return {
                "stdout": stdout.decode("utf-8", errors="ignore"),
                "stderr": stderr.decode("utf-8", errors="ignore"),
                "returncode": proc.returncode
            }
        except asyncio.TimeoutError:
            return {"error": "El comando excedió el tiempo límite de 30 segundos."}
        except Exception as e:
            return {"error": str(e)}