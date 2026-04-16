"""Service layer: call API and persist results into storage."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from hunter_sdk.models import Account, DomainSearch, EmailVerification
from hunter_sdk.storage.base import Storage

HunterRecord = EmailVerification | DomainSearch | Account


class HunterClientLike(Protocol):
    """Client interface for the service layer."""

    def email_verifier(self, *, email: str) -> EmailVerification:
        """Validate an email."""
        raise NotImplementedError

    def domain_search(
        self,
        *,
        domain: str,
        limit: int | None = None,
        offset: int | None = None,
    ) -> DomainSearch:
        """Search by domain."""
        raise NotImplementedError

    def account(self) -> Account:
        """Fetch account info."""
        raise NotImplementedError


@dataclass(frozen=True, slots=True)
class HunterService:
    """Orchestrates API calls and stores results in a sandbox storage."""

    client: HunterClientLike
    storage: Storage[str, HunterRecord]

    def verify_email(self, *, email: str) -> EmailVerification:
        """Verify email and store result."""
        record = self.client.email_verifier(email=email)
        key = _email_key(email)
        _upsert(self.storage, key, record)
        return record

    def search_domain(
        self,
        *,
        domain: str,
        limit: int | None = None,
        offset: int | None = None,
    ) -> DomainSearch:
        """Search domain and store result."""
        record = self.client.domain_search(
            domain=domain,
            limit=limit,
            offset=offset,
        )
        key = _domain_key(domain)
        _upsert(self.storage, key, record)
        return record

    def fetch_account(self) -> Account:
        """Fetch account and store result."""
        record = self.client.account()
        _upsert(self.storage, 'account', record)
        return record

    def get(self, key: str) -> HunterRecord:
        """Read stored record."""
        return self.storage.read(key)

    def delete(self, key: str) -> None:
        """Delete stored record."""
        self.storage.delete(key)


def _upsert(storage: Storage[str, HunterRecord], key: str, record: HunterRecord) -> None:
    """Insert or update a record."""
    if storage.exists(key):
        storage.update(key, record)
        return
    storage.create(key, record)


def _email_key(email: str) -> str:
    """Build a storage key for email verification."""
    return 'email:{0}'.format(email)


def _domain_key(domain: str) -> str:
    """Build a storage key for domain search."""
    return 'domain:{0}'.format(domain)
