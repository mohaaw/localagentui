# local_agent/lmstudio/client.py
from __future__ import annotations
import json, os
from pathlib import Path
from typing import AsyncGenerator, Dict, Any, Optional

try:
    import httpx
except Exception:
    httpx = None
try:
    import yaml
except Exception:
    yaml = None

class LMStudioClient:
    def __init__(self) -> None:
        # find config.yaml in package or project root or env var
        env_path = os.environ.get("LMSTUDIO_CONFIG")
        here = Path(__file__).resolve()
        package_dir = here.parent.parent
        project_root = package_dir.parent
        candidates = []
        if env_path:
            candidates.append(Path(env_path))
        candidates.append(package_dir / "config.yaml")
        candidates.append(project_root / "config.yaml")
        cfg = {}
        found = None
        for p in candidates:
            if p.exists():
                found = p
                break
        if found and yaml:
            try:
                cfg = yaml.safe_load(found.read_text(encoding="utf-8")) or {}
            except Exception:
                cfg = {}
        lm_cfg = cfg.get("lmstudio", {}) if isinstance(cfg, dict) else {}
        self.base_url = str(lm_cfg.get("base_url") or "http://localhost:1234/v1")
        if self.base_url.endswith("/chat/completions"):
            self.base_url = self.base_url[: -len("/chat/completions")]
        self.model = str(lm_cfg.get("model", "qwen2.5-coder-7b-instruct"))
        self.timeout = int(lm_cfg.get("timeout_seconds", 60) or 60)
        self.temperature = float(lm_cfg.get("temperature", 0.7) or 0.7)
        self.max_tokens = int(lm_cfg.get("max_tokens", 1024) or 1024)

    async def stream_chat(self, messages: list[Dict[str,str]], temperature: Optional[float]=None, max_tokens: Optional[int]=None) -> AsyncGenerator[str, None]:
        if httpx is None:
            raise RuntimeError("httpx is required in venv. pip install httpx")
        url = f"{self.base_url}/chat/completions"
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature if temperature is not None else self.temperature,
            "max_tokens": max_tokens if max_tokens is not None else self.max_tokens,
            "stream": True
        }
        async with httpx.AsyncClient(timeout=None) as client:
            try:
                async with client.stream("POST", url, json=payload, timeout=self.timeout) as resp:
                    if resp.status_code >= 400:
                        body = await resp.aread()
                        raise RuntimeError(f"LM Studio returned {resp.status_code}: {body.decode(errors='ignore')}")
                    async for raw in resp.aiter_lines():
                        if not raw:
                            continue
                        line = raw.strip()
                        if line.startswith("data:"):
                            line = line[len("data:"):].strip()
                        if not line:
                            continue
                        if line in ("[DONE]", '"[DONE]"'):
                            break
                        try:
                            obj = json.loads(line)
                        except Exception:
                            yield line
                            continue
                        try:
                            choices = obj.get("choices", [])
                            for ch in choices:
                                delta = ch.get("delta", {})
                                text = delta.get("content")
                                if text:
                                    yield text
                                else:
                                    # fallback
                                    msg = ch.get("message", {})
                                    if isinstance(msg, dict):
                                        content = msg.get("content")
                                        if isinstance(content, str):
                                            yield content
                                        elif isinstance(content, dict):
                                            parts = content.get("parts") or []
                                            for p in parts:
                                                yield p
                        except Exception:
                            continue
            except httpx.ConnectError as e:
                raise RuntimeError(f"Could not connect to LM Studio at {self.base_url}: {e}") from e

