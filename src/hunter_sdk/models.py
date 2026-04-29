"""Runtime-validated response models for Hunter.io API."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class EmailVerification(BaseModel):
    """Email verification response."""

    email: str
    result: str  # noqa: WPS110
    score: float
    regexp: bool
    disposable: bool
    webmail: bool

    model_config = ConfigDict(extra='allow')


class DomainEmail(BaseModel):
    """Domain search email record."""

    value: str  # noqa: WPS110
    type: str  # noqa: WPS110
    confidence: int | None = None
    first_name: str | None = None
    last_name: str | None = None
    position: str | None = None

    model_config = ConfigDict(extra='allow')


class DomainSearch(BaseModel):
    """Domain search response."""

    domain: str
    organization: str | None = None
    emails: list[DomainEmail]

    model_config = ConfigDict(extra='allow')


class AccountPlan(BaseModel):
    """Account plan info."""

    name: str

    model_config = ConfigDict(extra='allow')


class Account(BaseModel):
    """Account response."""

    email: str | None = None
    calls_left: int | None = None
    plan: AccountPlan | None = None

    model_config = ConfigDict(extra='allow')
