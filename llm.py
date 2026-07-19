from config import LLM_MODEL

try:
    from foundry_local_sdk import FoundryLocalManager
    _foundry_available = True
except ImportError:
    _foundry_available = False

_llm_model = None

def _get_llm_model():
    global _llm_model
    if _llm_model is not None:
        return _llm_model
    from foundry_manager import get_manager
    manager = get_manager()
    if manager is None:
        return None
    _llm_model = manager.catalog.get_model(LLM_MODEL)
    _llm_model.download()
    _llm_model.load()
    return _llm_model

def _foundry_generate(system_message: str, user_message: str) -> str:
    model = _get_llm_model()
    if model is None:
        raise Exception("Model yüklenemedi")
    client = model.get_chat_client()
    messages = [
        {"role": "system", "content": system_message},
        {"role": "user",   "content": user_message},
    ]
    response = client.complete_chat(messages)
    return response.choices[0].message.content.strip()

def generate_answer(system_message: str, user_message: str) -> str:
    if _foundry_available:
        try:
            return _foundry_generate(system_message, user_message)
        except Exception as e:
            return f"LLM hatası: {e}"
    return "⚠️ Foundry Local kullanılamıyor."
