from abc import ABC, abstractmethod
from typing import Dict, Any, AsyncGenerator, Iterator

class BaseProvider(ABC):
    def __init__(self, model_config: Dict[str, Any]):
        self.model_config = model_config
        self.model_name = model_config.get("model", "")

    @abstractmethod
    async def chat(self, messages: list, **kwargs) -> str:
        pass

    @abstractmethod
    def chat_stream(self, messages: list, **kwargs) -> Iterator[str]:
        """Generator síncrono para streaming"""
        pass

    def get_model_info(self) -> Dict[str, Any]:
        return {
            "model": self.model_name,
            "family": self.model_config.get("family", "unknown"),
            "description": self.model_config.get("description", ""),
            "types": self.model_config.get("types", [])
        }