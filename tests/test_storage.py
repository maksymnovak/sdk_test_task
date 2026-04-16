"""Storage tests."""

# flake8: noqa

from __future__ import annotations

import pytest

from hunter_sdk.storage.memory import InMemoryStorage


def test_storage_crud() -> None:
    storage: InMemoryStorage[str, int] = InMemoryStorage()

    assert storage.exists('a') is False

    storage.create('a', 1)
    assert storage.exists('a') is True
    assert storage.read('a') == 1

    storage.update('a', 2)
    assert storage.read('a') == 2

    storage.delete('a')
    assert storage.exists('a') is False


def test_storage_create_existing_raises() -> None:
    storage: InMemoryStorage[str, int] = InMemoryStorage()
    storage.create('a', 1)
    with pytest.raises(KeyError):
        storage.create('a', 2)


def test_storage_missing_key_raises() -> None:
    storage: InMemoryStorage[str, int] = InMemoryStorage()
    with pytest.raises(KeyError):
        storage.read('missing')
    with pytest.raises(KeyError):
        storage.update('missing', 1)
    with pytest.raises(KeyError):
        storage.delete('missing')

