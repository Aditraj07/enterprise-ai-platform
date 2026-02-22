import requests, json, os
from typing import Generator

OLLAMA_HOST = "http://127.0.0.1:11434"
DEFAULT_MODEL = "mistral"

def check_ollama_running() -> bool:
    try:
        r = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=3)
        return r.status_code == 200
    except:
        return False

def list_local_models() -> list:
    try:
        r = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=5)
        return [m["name"] for m in r.json().get("models", [])]
    except:
        return []

def call_llm(prompt: str, system: str = "", model: str = DEFAULT_MODEL, temperature: float = 0.3) -> str:
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    payload = {"model": model, "messages": messages, "stream": False, "options": {"temperature": temperature}}
    response = requests.post(f"{OLLAMA_HOST}/api/chat", json=payload, timeout=120)
    response.raise_for_status()
    return response.json()["message"]["content"].strip()

def stream_llm(prompt: str, system: str = "", model: str = DEFAULT_MODEL, temperature: float = 0.3) -> Generator:
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    payload = {"model": model, "messages": messages, "stream": True, "options": {"temperature": temperature}}
    with requests.post(f"{OLLAMA_HOST}/api/chat", json=payload, stream=True, timeout=120) as response:
        for line in response.iter_lines():
            if line:
                chunk = json.loads(line)
                if not chunk.get("done", False):
                    yield chunk["message"]["content"]
