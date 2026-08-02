from __future__ import annotations


class MemoryStore:
    def __init__(self, notes: list[str] | None = None) -> None:
        self._notes = notes if notes is not None else []

    def recall(self) -> list[str]:
        return list(self._notes)

    def store(self, note: str) -> None:
        clean_note = note.strip()
        if clean_note and clean_note not in self._notes:
            self._notes.append(clean_note)
