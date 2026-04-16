"""Response models for Hunter.io API."""

from __future__ import annotations

from typing import NotRequired, TypedDict


class EmailVerification(TypedDict, total=False):
    """Email verification response."""

    email: str
    result: str  # noqa: WPS110
    score: float
    regexp: bool
    disposable: bool
    webmail: bool


class DomainEmail(TypedDict, total=False):
    """Domain search email record."""

    value: str  # noqa: WPS110
    type: str  # noqa: WPS110
    confidence: int
    first_name: str
    last_name: str
    position: str


class DomainSearch(TypedDict, total=False):
    """Domain search response."""

    domain: str
    organization: str
    emails: list[DomainEmail]


class AccountPlan(TypedDict, total=False):
    """Account plan info."""

    name: str


class Account(TypedDict, total=False):
    """Account response."""

    email: str
    calls_left: int
    plan: NotRequired[AccountPlan]
