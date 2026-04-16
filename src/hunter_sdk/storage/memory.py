"""In-memory dict-backed storage."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Generic, TypeVar

from hunter_sdk.storage.base import Storage

KeyT = TypeVar('KeyT', bound=str)
ValueT = TypeVar('ValueT')


@dataclass(slots=True)
class InMemoryStorage(Generic[KeyT, ValueT], Storage[KeyT, ValueT]):
    """A simple dict-based storage."""

    records: Dict[KeyT, ValueT] = field(default_factory=dict)

    def create(self, key: KeyT, record: ValueT) -> None:
        """Create a new record."""
        if key in self.records:
            raise KeyError('Key already exists: {0}'.format(key))
        self.records[key] = record

    def read(self, key: KeyT) -> ValueT:
        """Read a record."""
        try:
            return self.records[key]
        except KeyError as exc:
            raise KeyError('Key not found: {0}'.format(key)) from exc

    def update(self, key: KeyT, record: ValueT) -> None:
        """Update an existing record."""
        if key not in self.records:
            raise KeyError('Key not found: {0}'.format(key))
        self.records[key] = record

    def delete(self, key: KeyT) -> None:
        """Delete a record."""
        removed = self.records.pop(key, None)
        if removed is None:
            raise KeyError('Key not found: {0}'.format(key))

    def exists(self, key: KeyT) -> bool:
        """Check if a record exists."""
        return key in self.records
