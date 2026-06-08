import ollama
import asyncio
from typing import Dict, Any, Iterator
from .base import BaseProvider

class OllamaProvider(BaseProvider):
    async def chat(self, messages: list, **kwargs) -> str:
        try:
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: ollama.chat(
                    model=self.model_name,
                    messages=messages,
                    **kwargs
                )
            )
            return response["message"]["content"]
        except Exception as e:
            raise Exception(f"Ollama chat error: {str(e)}")

    def chat_stream(self, messages: list, **kwargs) -> Iterator[str]:
        try:
            stream = ollama.chat(
                model=self.model_name,
                messages=messages,
                stream=True,
                **kwargs
            )
            for chunk in stream:
                if "message" in chunk and "content" in chunk["message"]:
                    yield chunk["message"]["content"]
        except Exception as e:
            raise Exception(f"Ollama stream error: {str(e)}")