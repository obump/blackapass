from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class UserDirectory:
    def __init__(self, path: str) -> None:
        self._path = Path(path)
        self._users = self._load()

    def find_by_uid(self, uid: str) -> dict[str, Any] | None:
        return self._users.get(uid)

    def _load(self) -> dict[str, dict[str, Any]]:
        if not self._path.exists():
            return {}
        with self._path.open("r", encoding="utf-8") as file:
            payload = json.load(file)
        if isinstance(payload, dict):
            return {str(uid): value for uid, value in payload.items() if isinstance(value, dict)}
        if isinstance(payload, list):
            users: dict[str, dict[str, Any]] = {}
            for item in payload:
                if isinstance(item, dict) and item.get("uid"):
                    users[str(item["uid"])] = item
            return users
        return {}
