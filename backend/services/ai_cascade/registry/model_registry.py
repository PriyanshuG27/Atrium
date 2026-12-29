from enum import Enum
from typing import Set, Dict, Any, List, Optional
from pydantic import BaseModel

class ModelCapability(str, Enum):
    TEXT_GENERATION = "text_generation"
    STRUCTURED_JSON = "structured_json"
    SPEECH_TO_TEXT = "speech_to_text"
    VISION = "vision"

class ModelMetadata(BaseModel):
    model_id: str
    provider_name: str
    capabilities: Set[ModelCapability]
    context_window: int
    max_output_tokens: int
    latency_class: str = "medium"
    is_active: bool = True

    @property
    def max_context_tokens(self) -> int:
        return self.context_window

    @property
    def cost_per_million_input(self) -> float:
        from backend.services.ai_cascade.telemetry.cost_manager import MODEL_PRICING
        return MODEL_PRICING.get(self.model_id, {}).get("input_cost_per_1m", 0.0)

    @property
    def cost_per_million_output(self) -> float:
        from backend.services.ai_cascade.telemetry.cost_manager import MODEL_PRICING
        return MODEL_PRICING.get(self.model_id, {}).get("output_cost_per_1m", 0.0)


class ModelRegistry:
    """Registry tracking available models and capabilities."""
    _models: Dict[str, ModelMetadata] = {}

    @classmethod
    def register_model(cls, meta: ModelMetadata) -> None:
        cls._models[meta.model_id] = meta

    @classmethod
    def get_model(cls, model_id: str) -> ModelMetadata:
        if model_id not in cls._models:
            # Try to match key or raise
            matched_key = None
            for key in cls._models:
                if key in model_id or model_id in key:
                    matched_key = key
                    break
            if not matched_key:
                raise ValueError(f"Model '{model_id}' is not registered.")
            return cls._models[matched_key]
        return cls._models[model_id]

    @classmethod
    def get_models_by_capability(cls, capability: ModelCapability) -> List[ModelMetadata]:
        return [
            m for m in cls._models.values()
            if m.is_active and capability in m.capabilities
        ]

# Pre-populate registry with verified active models (Dec 2026)
DEFAULT_MODELS = [
    # Gemini
    ModelMetadata(
        model_id="gemini-3.5-flash-lite",
        provider_name="gemini",
        capabilities={ModelCapability.TEXT_GENERATION, ModelCapability.STRUCTURED_JSON, ModelCapability.SPEECH_TO_TEXT, ModelCapability.VISION},
        context_window=1048576,
        max_output_tokens=65536,
        latency_class="low"
    ),
    ModelMetadata(
        model_id="gemini-3.8-flash",
        provider_name="gemini",
        capabilities={ModelCapability.TEXT_GENERATION, ModelCapability.STRUCTURED_JSON, ModelCapability.SPEECH_TO_TEXT, ModelCapability.VISION},
        context_window=1048576,
        max_output_tokens=65536,
        latency_class="low"
    ),
    ModelMetadata(
        model_id="gemini-3.1-flash-lite",
        provider_name="gemini",
        capabilities={ModelCapability.TEXT_GENERATION, ModelCapability.STRUCTURED_JSON, ModelCapability.SPEECH_TO_TEXT, ModelCapability.VISION},
        context_window=1048576,
        max_output_tokens=65536,
        latency_class="low"
    ),
    ModelMetadata(
        model_id="gemini-transcribe-1",
        provider_name="gemini",
        capabilities={ModelCapability.SPEECH_TO_TEXT},
        context_window=1048576,
        max_output_tokens=262144,
        latency_class="low"
    ),
    # Groq Text
    ModelMetadata(
        model_id="openai/gpt-oss-120b",
        provider_name="groq",
        capabilities={ModelCapability.TEXT_GENERATION, ModelCapability.STRUCTURED_JSON},
        context_window=131072,
        max_output_tokens=65536,
        latency_class="low"
    ),
    ModelMetadata(
        model_id="openai/gpt-oss-20b",
        provider_name="groq",
        capabilities={ModelCapability.TEXT_GENERATION, ModelCapability.STRUCTURED_JSON},
        context_window=131072,
        max_output_tokens=65536,
        latency_class="low"
    ),
    ModelMetadata(
        model_id="qwen/qwen3.8-27b",
        provider_name="groq",
        capabilities={ModelCapability.TEXT_GENERATION, ModelCapability.STRUCTURED_JSON},
        context_window=131072,
        max_output_tokens=16384,
        latency_class="low"
    ),
    # Groq Audio
    ModelMetadata(
        model_id="whisper-large-v3-turbo",
        provider_name="groq",
        capabilities={ModelCapability.SPEECH_TO_TEXT},
        context_window=224288,
        max_output_tokens=0,
        latency_class="low"
    ),
    ModelMetadata(
        model_id="whisper-large-v3",
        provider_name="groq",
        capabilities={ModelCapability.SPEECH_TO_TEXT},
        context_window=224288,
        max_output_tokens=0,
        latency_class="low"
    ),
    # Nvidia NIM (verified against integrate.api.nvidia.com/v1/models)
    ModelMetadata(
        model_id="nvidia/nemotron-3.5-bolt-e4b",
        provider_name="nvidia",
        capabilities={ModelCapability.TEXT_GENERATION, ModelCapability.STRUCTURED_JSON},
        context_window=131072,
        max_output_tokens=4096,
        latency_class="low"
    ),
    ModelMetadata(
        model_id="nvidia/nemotron-3.5-lightning-30b-a3b",
        provider_name="nvidia",
        capabilities={ModelCapability.TEXT_GENERATION, ModelCapability.STRUCTURED_JSON},
        context_window=1048576,
        max_output_tokens=32768,
        latency_class="low"
    ),
    ModelMetadata(
        model_id="nvidia/nemotron-3.5-super-vl-120b-a12b",
        provider_name="nvidia",
        capabilities={ModelCapability.VISION},
        context_window=1048576,
        max_output_tokens=16384,
        latency_class="medium"
    ),
    ModelMetadata(
        model_id="qwen/qwen4-35b-a3b",
        provider_name="nvidia",
        capabilities={ModelCapability.TEXT_GENERATION, ModelCapability.STRUCTURED_JSON, ModelCapability.VISION},
        context_window=1048576,
        max_output_tokens=16384,
        latency_class="low"
    ),
    ModelMetadata(
        model_id="nvidia/cosmos-reason2-8b",
        provider_name="nvidia",
        capabilities={ModelCapability.VISION},
        context_window=262144,
        max_output_tokens=8192,
        latency_class="medium"
    ),
    # OpenRouter (verified free models from openrouter.ai/api/v1/models)
    ModelMetadata(
        model_id="z-ai/glm-5.3:free",
        provider_name="openrouter",
        capabilities={ModelCapability.TEXT_GENERATION, ModelCapability.STRUCTURED_JSON},
        context_window=1048576,
        max_output_tokens=16384,
        latency_class="medium"
    ),
    ModelMetadata(
        model_id="nvidia/nemotron-3.5-super-vl:free",
        provider_name="openrouter",
        capabilities={ModelCapability.TEXT_GENERATION, ModelCapability.STRUCTURED_JSON},
        context_window=1000000,
        max_output_tokens=16384,
        latency_class="medium"
    ),
    ModelMetadata(
        model_id="google/gemma-4-31b-it:free",
        provider_name="openrouter",
        capabilities={ModelCapability.TEXT_GENERATION, ModelCapability.STRUCTURED_JSON},
        context_window=262144,
        max_output_tokens=16384,
        latency_class="medium"
    ),
    ModelMetadata(
        model_id="openrouter/free",
        provider_name="openrouter",
        capabilities={ModelCapability.TEXT_GENERATION, ModelCapability.STRUCTURED_JSON},
        context_window=200000,
        max_output_tokens=8192,
        latency_class="medium"
    ),
    # Modal
    ModelMetadata(
        model_id="modal-summary",
        provider_name="modal",
        capabilities={ModelCapability.TEXT_GENERATION},
        context_window=16384,
        max_output_tokens=2048,
        latency_class="medium"
    ),
    ModelMetadata(
        model_id="modal-transcribe",
        provider_name="modal",
        capabilities={ModelCapability.SPEECH_TO_TEXT},
        context_window=224288,
        max_output_tokens=0,
        latency_class="medium"
    ),
    ModelMetadata(
        model_id="modal-tags",
        provider_name="modal",
        capabilities={ModelCapability.TEXT_GENERATION},
        context_window=16384,
        max_output_tokens=2048,
        latency_class="medium"
    ),
    ModelMetadata(
        model_id="modal-rag",
        provider_name="modal",
        capabilities={ModelCapability.TEXT_GENERATION},
        context_window=16384,
        max_output_tokens=2048,
        latency_class="medium"
    ),
    # Cerebras (verified against api.cerebras.ai/public/v1/models)
    ModelMetadata(
        model_id="gpt-oss-120b",
        provider_name="cerebras",
        capabilities={ModelCapability.TEXT_GENERATION, ModelCapability.STRUCTURED_JSON},
        context_window=131072,
        max_output_tokens=40960,
        latency_class="low"
    ),
    ModelMetadata(
        model_id="qwen-3.8-27b",
        provider_name="cerebras",
        capabilities={ModelCapability.TEXT_GENERATION, ModelCapability.STRUCTURED_JSON},
        context_window=65536,
        max_output_tokens=32768,
        latency_class="low"
    )
]

for model in DEFAULT_MODELS:
    ModelRegistry.register_model(model)
