import json
from pathlib import Path
from typing import Optional, Dict, Any

class TaskDecisionTree:
    def __init__(self, model_config_path: str):
        self.model_config_path = Path(model_config_path)
        self.models_data = self._load_models()

    def _load_models(self) -> Dict[str, Any]:
        if not self.model_config_path.exists():
            raise FileNotFoundError(f"Model configuration not found at {self.model_config_path}")
        
        with self.model_config_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def _get_model_by_type(self, task_type: str) -> Optional[Dict[str, Any]]:
        for family, models in self.models_data.items():
            for model in models:
                if task_type in model.get("types", []):
                    # Inyectar la familia en el diccionario antes de devolverlo
                    model_with_family = model.copy()
                    model_with_family["family"] = family
                    return model_with_family
        return None

    def evaluate(self, prompt: str) -> Dict[str, Any]:
        prompt_lower = prompt.lower()
        
        if any(keyword in prompt_lower for keyword in ["reason", "think step by step", "logic", "razonar", "piensa paso a paso", "lógica", "analizar profundamente"]):
            task_type = "reasoning-tasks"
            
        elif any(keyword in prompt_lower for keyword in ["screenshot", "image", "photo", "picture", "ui", "vision", "imagen", "dibujo", "interfaz", "ui-analysis"]):
            if any(keyword in prompt_lower for keyword in ["read text", "extract text", "ocr", "transcribir", "texto de"]):
                task_type = "ocr"
            else:
                task_type = "image"
                
        elif any(keyword in prompt_lower for keyword in ["code", "function", "bug", "python", "error", "script", "api", "código", "programar", "desarrollar"]):
            task_type = "code"
            
        elif any(keyword in prompt_lower for keyword in ["resumir", "resumen", "resumelo", "summary", "light", "simple"]):
            task_type = "light-tasks"
            
        else:
            task_type = "text"

        selected_model = self._get_model_by_type(task_type)
        
        if selected_model is None:
            selected_model = self._get_model_by_type("text")
            
        if selected_model is None:
            selected_model = {
                "model": "qwen3:8b", 
                "types": ["text"], 
                "family": "qwen",
                "description": "Fallback default model"
            }
            
        return selected_model

def model_selection(prompt: str) -> Dict[str, Any]:
    config_path = Path(__file__).resolve().parent.parent / "models" / "model.json"
    
    try:
        router = TaskDecisionTree(model_config_path=str(config_path))
        return router.evaluate(prompt)
    except Exception as e:
        print(f"Error in model selection: {e}")
        return {
            "model": "qwen3:8b", 
            "types": ["text"], 
            "family": "qwen",
            "description": "Fallback default model due to error"
        }