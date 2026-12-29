from typing import List
from backend.services.ai_cascade.models import PipelineContext
from backend.services.ai_cascade.registry.model_registry import ModelCapability
from backend.services.ai_cascade.pipelines.base import BasePipeline
from backend.services.ai_cascade.pipelines.context_builder import prompt_context_builder

# Mood definitions for context question prompting
MOODS = {
    "curiosity": {
        "description": "Ask which specific detail, claim, or example in the content caught their attention.",
        "example": "Which part of Kobe's practice routine stood out most?"
    },
    "friction": {
        "description": "Ask what they disagree with, doubt, or want to pressure-test in the author's claim.",
        "example": "Where do you disagree with their approach?"
    },
    "future": {
        "description": "Ask how or where they plan to apply this specific item.",
        "example": "Where do you plan to apply this first?"
    },
    "timing": {
        "description": "Ask what specific task or problem triggered saving this right now.",
        "example": "What were you working on when you saved this?"
    }
}


class SummaryPipeline(BasePipeline):
    @property
    def name(self) -> str:
        return "summary"

    @property
    def required_capabilities(self) -> List[ModelCapability]:
        return [ModelCapability.TEXT_GENERATION, ModelCapability.STRUCTURED_JSON]

    def build_system_prompt(self, context: PipelineContext) -> str:
        return (
            "You are Recall, a concise research and note-taking assistant. "
            "Extract concrete facts, structure, names, and numbers with zero fluff, emojis, or hype. "
            "Follow the requested JSON schema strictly."
        )

    def build_user_prompt(self, context: PipelineContext) -> str:
        mood_category = context.metadata.get("mood_category")
        mood_instruction = ""
        if mood_category and mood_category in MOODS:
            mood_info = MOODS[mood_category]
            mood_instruction = (
                f"Generate 'context_prompt' matching this angle:\n"
                f"Mood: {mood_category}\n"
                f"Focus: {mood_info['description']}\n"
                f"Style: {mood_info['example']}\n"
                f"Keep it to 1 direct sentence under 18 words, anchored to a specific detail in the content."
            )

        return prompt_context_builder.build_prompt(
            "summary_v1.jinja",
            {
                "transcript": context.transcript or "",
                "mood_instruction": mood_instruction
            }
        )
