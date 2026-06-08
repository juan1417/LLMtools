import os
from pathlib import Path
from typing import Any, Dict
from tools.base import BaseTool

class ReadFileTool(BaseTool):
    name = "read_file"
    description = "Lee el contenido de un archivo en el sistema de archivos local."
    parameters = {
        "type": "object",
        "properties": {
            "file_path": {"type": "string", "description": "La ruta absoluta o relativa del archivo a leer."}
        },
        "required": ["file_path"]
    }

    async def execute(self, **kwargs) -> Any:
        file_path = kwargs.get("file_path")
        if not file_path:
            return {"error": "El parámetro 'file_path' es requerido"}
        
        path = Path(file_path)
        if not path.exists():
            return {"error": f"El archivo no existe en la ruta: {file_path}"}
        try:
            return {"content": path.read_text(encoding="utf-8")}
        except Exception as e:
            return {"error": str(e)}

class WriteFileTool(BaseTool):
    name = "write_file"
    description = "Escribe o sobrescribe contenido en un archivo local."
    parameters = {
        "type": "object",
        "properties": {
            "file_path": {"type": "string", "description": "La ruta del archivo."},
            "content": {"type": "string", "description": "El contenido a escribir."}
        },
        "required": ["file_path", "content"]
    }

    async def execute(self, **kwargs) -> Any:
        file_path = kwargs.get("file_path")
        content = kwargs.get("content")
        
        if not file_path or content is None:
            return {"error": "Los parámetros 'file_path' y 'content' son requeridos"}
        
        try:
            path = Path(file_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            return {"status": "success", "message": f"Archivo escrito en {file_path}"}
        except Exception as e:
            return {"error": str(e)}