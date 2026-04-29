"""Service layer tests."""

# flake8: noqa

from __future__ import annotations

from dataclasses import dataclass

from hunter_sdk.models import Account, DomainSearch, EmailVerification
from hunter_sdk.service import HunterLookupService, HunterRecord
from hunter_sdk.storage.memory import InMemoryStorage


@dataclass(slots=True)
class FakeHunterClient:
    email_calls: int = 0
    domain_calls: int = 0
    account_calls: int = 0

    def verify_email(self, *, email: str) -> EmailVerification:
        self.email_calls += 1
        return {
            'email': email,
            'result': 'deliverable',
            'score': 99.0,
            'regexp': True,
            'disposable': False,
            'webmail': False,
        }

    def search_domain(
        self,
        *,
        domain: str,
        limit: int | None = None,
        offset: int | None = None,
    ) -> DomainSearch:
        self.domain_calls += 1
        _ = (limit, offset)
        return {
            'domain': domain,
            'organization': 'Example Inc',
            'emails': [
                {
                    'value': f'info@{domain}',
                    'type': 'generic',
                    'confidence': 80,
                },
            ],
        }

    def get_account(self) -> Account:
        self.account_calls += 1
        return {
            'email': 'user@example.com',
            'calls_left': 10,
            'plan': {'name': 'Free'},
        }


def test_service_stores_results() -> None:
    client = FakeHunterClient()
    storage: InMemoryStorage[str, HunterRecord] = InMemoryStorage()
    service = HunterLookupService(client=client, storage=storage)

    email_result = service.verify_email(email="a@example.com")
    assert email_result['email'] == 'a@example.com'
    assert storage.read("email:a@example.com") == email_result
    assert client.email_calls == 1

    domain_result = service.search_domain(domain="example.com")
    assert domain_result['domain'] == 'example.com'
    assert storage.read("domain:example.com") == domain_result
    assert client.domain_calls == 1

    account_result = service.fetch_account()
    assert storage.read("account") == account_result
    assert client.account_calls == 1


def test_service_upserts() -> None:
    client = FakeHunterClient()
    storage: InMemoryStorage[str, HunterRecord] = InMemoryStorage()
    service = HunterLookupService(client=client, storage=storage)

    first = service.verify_email(email="a@example.com")
    second = service.verify_email(email="a@example.com")

    assert first['email'] == second['email']
    assert storage.read("email:a@example.com") == second
    assert client.email_calls == 2

