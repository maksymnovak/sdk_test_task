"""Storage abstraction for sandbox data persistence."""

from __future__ import annotations

from typing import Protocol, TypeVar

KeyT = TypeVar('KeyT', bound=str, contravariant=True)
ValueT = TypeVar('ValueT')


class Storage(Protocol[KeyT, ValueT]):
    """CRUD storage interface."""

    def create(self, key: KeyT, record: ValueT) -> None:
        """Create a new record."""

    def read(self, key: KeyT) -> ValueT:
        """Read a record."""

    def update(self, key: KeyT, record: ValueT) -> None:
        """Update an existing record."""

    def delete(self, key: KeyT) -> None:
        """Delete a record."""

    def exists(self, key: KeyT) -> bool:
        """Return True if record exists."""
