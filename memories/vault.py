import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

class ObsidianVaultManager:
    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.learning_path = self.vault_path / "LLM_Learnings"
        self.learning_path.mkdir(parents=True, exist_ok=True)

    def save_learning_experience(
        self,
        topic: str,
        original_prompt: str,
        failed_response: str,
        error_feedback: str,
        model_used: str
    ) -> str:
        safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_')).rstrip()
        filename = f"{datetime.now().strftime('%Y-%m-%d')}_{safe_topic.replace(' ', '_')}.md"
        filepath = self.learning_path / filename

        markdown_content = f"""---
date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
tags:
  - learning
  - error_log
  - {topic.replace(' ', '_')}
model_used: {model_used}
---

# Experiencia de Aprendizaje: {topic}

## Contexto
- **Prompt Original:** {original_prompt}
- **Modelo Utilizado:** [[{model_used}]]

## El Error Detectado
{error_feedback}

## Respuesta Inicial Fallida
{failed_response}

## Lección Aprendida / Estrategia de Corrección
> [!summary] Acción Futura
> La próxima vez que se detecte una solicitud similar, evitar el enfoque inicial y priorizar: [Aquí se insertará la corrección o el nuevo enfoque].

## Conceptos Relacionados
[[{topic}]]
"""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(markdown_content)

        return str(filepath)

    def retrieve_past_lessons(self, topic: str) -> str:
        return f"Buscando lecciones previas sobre: {topic}..."