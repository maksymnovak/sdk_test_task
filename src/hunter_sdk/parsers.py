"""Response parsers with runtime validation."""

from __future__ import annotations

from hunter_sdk.models import Account, DomainSearch, EmailVerification


def parse_email_verification(payload: dict[str, object]) -> EmailVerification:
    """Parse and validate email verification payload."""
    return EmailVerification.model_validate(payload)


def parse_domain_search(payload: dict[str, object]) -> DomainSearch:
    """Parse and validate domain search payload."""
    return DomainSearch.model_validate(payload)


def parse_account(payload: dict[str, object]) -> Account:
    """Parse and validate account payload."""
    return Account.model_validate(payload)
