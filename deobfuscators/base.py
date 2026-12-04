"""
Base interface for family-specific deobfuscators.

Every plugin should expose:

    def deobfuscate(source: str, **options) -> str
    def identify(source: str) -> float   # optional confidence 0..1

Keep plugins pure where possible (no network, no file writes).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class Deobfuscator(ABC):
    family_id: str = "unknown"
    family_name: str = "Unknown"

    @abstractmethod
    def deobfuscate(self, source: str, **options: Any) -> str:
        """Return best-effort deobfuscated / cleaned source."""

    def identify(self, source: str) -> float:
        """Optional secondary confidence check (0.0 – 1.0)."""
        return 0.0

    def info(self) -> dict[str, Any]:
        return {
            "id": self.family_id,
            "name": self.family_name,
        }


class StubDeobfuscator(Deobfuscator):
    """Placeholder until a real pipeline is implemented."""

    def __init__(self, family_id: str, family_name: str, notes: str = ""):
        self.family_id = family_id
        self.family_name = family_name
        self.notes = notes

    def deobfuscate(self, source: str, **options: Any) -> str:
        header = (
            f"-- [obf] {self.family_name} deobfuscator is a STUB\n"
            f"-- Implement pipeline in deobfuscators/{self.family_id}/\n"
        )
        if self.notes:
            header += f"-- Notes: {self.notes}\n"
        header += "-- Original source follows:\n\n"
        return header + source
