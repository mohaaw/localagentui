from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict

try:
    import yaml  # type: ignore
except Exception:
    # Minimal YAML loader fallback (supports our simple config only: key: value pairs, nested via 2-space indent)
    yaml = None


def _simple_yaml_load(text: str) -> Dict[str, Any]:
    """Very small YAML subset parser for our config if PyYAML is unavailable."""
    result: Dict[str, Any] = {}
    stack: list[tuple[int, dict]] = [(0, result)]
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if not line or line.lstrip().startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        while stack and indent < stack[-1][0]:
            stack.pop()
        key, sep, val = line.strip().partition(":")
        if not sep:
            continue
        key = key.strip()
        val = val.strip()
        if not val:
            new_map: dict = {}
            stack[-1][1][key] = new_map
            stack.append((indent + 2, new_map))
        else:
            # try parse
            if val.startswith('"') and val.endswith('"'):
                val = val[1:-1]
            elif val in ("true", "false"):
                val = val == "true"
            else:
                try:
                    if "." in val:
                        val = float(val)
                    else:
                        val = int(val)
                except ValueError:
                    pass
            stack[-1][1][key] = val
    return result


def load_yaml_or_exit(path: Path) -> Dict[str, Any]:
    if not path.exists():
        print(f"Config file not found: {path}", file=sys.stderr)
        sys.exit(2)
    text = path.read_text(encoding="utf-8")
    if yaml is not None:
        return yaml.safe_load(text) or {}
    return _simple_yaml_load(text)

