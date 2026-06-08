from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import AsyncGenerator, List, Optional, Dict, Any
import json
import uuid
from datetime import datetime
from pathlib import Path

from llm.router import model_selection
from llm.providers.ollama import OllamaProvider

app = FastAPI(title="LLMTools API")

# Modelos Pydantic
class ChatRequest(BaseModel):
    prompt: str
    stream: bool = False

class OpenAIMessage(BaseModel):
    role: str
    content: str

class OpenAIChatRequest(BaseModel):
    model: str
    messages: List[OpenAIMessage]
    stream: bool = False

# Función auxiliar para streaming
# En router/endpoints.py, corrige la función stream_chat_response:

import asyncio

async def stream_chat_response(provider: OllamaProvider, messages: list, model_config: dict) -> AsyncGenerator[str, None]:
    """Genera eventos SSE con cada chunk del modelo"""
    try:
        # Ejecutar el generator síncrono en un thread
        loop = asyncio.get_event_loop()
        stream = await loop.run_in_executor(
            None,
            lambda: provider.chat_stream(messages=messages)
        )
        
        for chunk in stream:
            data = {
                "id": f"chatcmpl-{uuid.uuid4()}",
                "object": "chat.completion.chunk",
                "created": int(datetime.now().timestamp()),
                "model": model_config.get("model"),
                "choices": [{
                    "index": 0,
                    "delta": {"content": chunk},
                    "finish_reason": None
                }]
            }
            yield f"data: {json.dumps(data)}\n\n"
        
        yield f"data: {json.dumps({'choices': [{'finish_reason': 'stop'}]})}\n\n"
        yield "data: [DONE]\n\n"
        
    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"

# Endpoint principal con streaming
@app.post("/api/chat")
async def chat(request: ChatRequest):
    try:
        model_config = model_selection(request.prompt)
        provider = OllamaProvider(model_config=model_config)
        
        messages = [{"role": "user", "content": request.prompt}]
        
        if request.stream:
            return StreamingResponse(
                stream_chat_response(provider, messages, model_config),
                media_type="text/event-stream"
            )
        
        response = await provider.chat(messages=messages)
        
        return {
            "response": response,
            "model_used": model_config.get("model"),
            "model_family": model_config.get("family"),
            "task_type": model_config.get("types", [])
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Endpoint compatible con OpenAI (para Open WebUI)
@app.post("/v1/chat/completions")
async def chat_completions(request: OpenAIChatRequest):
    try:
        user_message = request.messages[-1].content if request.messages else ""
        model_config = model_selection(user_message)
        provider = OllamaProvider(model_config=model_config)
        
        ollama_messages = [
            {"role": msg.role, "content": msg.content} 
            for msg in request.messages
        ]
        
        if request.stream:
            return StreamingResponse(
                stream_chat_response(provider, ollama_messages, model_config),
                media_type="text/event-stream"
            )
        
        response = await provider.chat(messages=ollama_messages)
        
        return {
            "id": f"chatcmpl-{uuid.uuid4()}",
            "object": "chat.completion",
            "created": int(datetime.now().timestamp()),
            "model": model_config.get("model"),
            "choices": [{
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": response
                },
                "finish_reason": "stop"
            }],
            "usage": {
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/v1/models")
async def list_models():
    return [
        {"id": "qwen3:8b", "object": "model", "owned_by": "qwen"},
        {"id": "qwen3-vl:8b", "object": "model", "owned_by": "qwen"},
        {"id": "gemma4:8b", "object": "model", "owned_by": "gemma"},
        {"id": "deepseek-r1:8b", "object": "model", "owned_by": "deepseek"},
    ]

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "LLMTools"}