# foundry_manager.py
# Tek bir yerden FoundryLocalManager başlatılır, her modül buradan alır.

_initialized = False

def get_manager():
    global _initialized
    try:
        from foundry_local_sdk import FoundryLocalManager, Configuration
        if not _initialized:
            config = Configuration(app_name="rag-assistant")
            FoundryLocalManager.initialize(config)
            _initialized = True
        return FoundryLocalManager.instance
    except Exception as e:
        print(f"[Foundry] Manager alınamadı: {e}")
        return None
