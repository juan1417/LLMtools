from typing import Dict, Any
from llm.router import TaskDecisionTree
from memories.vault import ObsidianVaultManager

class SelfCorrectingOrchestrator:
    def __init__(self, router: TaskDecisionTree, vault_manager: ObsidianVaultManager):
        self.router = router
        self.vault = vault_manager

    def handle_error_and_escalate(
        self, 
        prompt: str, 
        initial_model: Dict[str, Any], 
        failed_response: str, 
        error_feedback: str
    ) -> Dict[str, Any]:
        topic = self._extract_topic(prompt)
        
        self.vault.save_learning_experience(
            topic=topic,
            original_prompt=prompt,
            failed_response=failed_response,
            error_feedback=error_feedback,
            model_used=initial_model.get("model", "unknown")
        )

        escalated_prompt = (
            f"ATENCIÓN: Un intento anterior de resolver esta tarea falló.\n"
            f"ERROR REPORTADO: {error_feedback}\n"
            f"RESPUESTA ANTERIOR: {failed_response}\n\n"
            f"INSTRUCCIÓN: Analiza por qué falló el enfoque anterior. Proporciona una solución corregida, paso a paso, evitando el error mencionado.\n"
            f"SOLICITUD ORIGINAL DEL USUARIO: {prompt}"
        )

        fallback_model = self.router._get_model_by_type("reasoning-tasks")
        if not fallback_model:
            fallback_model = self.router._get_model_by_type("code")
        if not fallback_model:
            fallback_model = self.router._get_model_by_type("text")

        return {
            "new_prompt": escalated_prompt,
            "new_model": fallback_model,
            "learning_saved_path": f"LLM_Learnings/{topic.replace(' ', '_')}",
            "status": "escalated"
        }

    def _extract_topic(self, prompt: str) -> str:
        words = prompt.lower().split()
        stop_words = {"the", "a", "an", "is", "are", "how", "to", "create", "make", "write", "el", "la", "los", "las", "un", "una"}
        meaningful = [w.strip(".,!?\"'") for w in words if w not in stop_words and len(w) > 3]
        return " ".join(meaningful[:3]) if meaningful else "general_task"