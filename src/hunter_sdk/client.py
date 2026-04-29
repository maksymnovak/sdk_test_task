"""API client."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import TypeVar

import httpx
from pydantic import ValidationError

from hunter_sdk.config import HunterConfig
from hunter_sdk.exceptions import HunterApiError
from hunter_sdk.models import Account, DomainSearch, EmailVerification
from hunter_sdk.parsers import parse_account, parse_domain_search, parse_email_verification

HTTP_ERROR_STATUS = 400
ParsedModel = TypeVar(
    'ParsedModel',
    Account,
    DomainSearch,
    EmailVerification,
)


class HunterClient:
    """Hunter.io API client (sync)."""

    def __init__(self, config: HunterConfig) -> None:
        """Create a client instance."""
        self.config = config
        self._client = httpx.Client(
            base_url=config.base_url,
            timeout=config.timeout_seconds,
            headers={'Accept': 'application/json'},
        )

    def verify_email(self, *, email: str) -> EmailVerification:
        """Validate an email via Hunter.io."""
        payload = _get_data(
            self._client,
            self.config.api_key,
            '/email-verifier',
            {'email': email},
        )
        return _validate_payload(parse_email_verification, payload)

    def search_domain(
        self,
        *,
        domain: str,
        limit: int | None = None,
        offset: int | None = None,
    ) -> DomainSearch:
        """Search emails by domain via Hunter.io."""
        query: dict[str, str] = {'domain': domain}
        if limit is not None:
            query['limit'] = str(limit)
        if offset is not None:
            query['offset'] = str(offset)
        payload = _get_data(
            self._client,
            self.config.api_key,
            '/domain-search',
            query,
        )
        return _validate_payload(parse_domain_search, payload)

    def get_account(self) -> Account:
        """Fetch account information."""
        payload = _get_data(self._client, self.config.api_key, '/account', {})
        return _validate_payload(parse_account, payload)

    def close(self) -> None:
        """Close underlying HTTP session."""
        self._client.close()

    def __enter__(self) -> 'HunterClient':
        """Enter context manager."""
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        """Exit context manager."""
        self.close()


def _get_data(
    client: httpx.Client,
    api_key: str,
    path: str,
    query: Mapping[str, str],
) -> dict[str, object]:
    """Perform a GET request and return `data` field."""
    request_params = dict(query)
    request_params['api_key'] = api_key

    try:
        response = client.get(path, params=request_params)
    except httpx.HTTPError as exc:  # pragma: no cover
        raise HunterApiError('Network error') from exc

    payload = _parse_json(response)
    if response.status_code >= HTTP_ERROR_STATUS:
        raise HunterApiError(_error_message(payload), status_code=response.status_code)

    data_obj = payload.get('data')
    if not isinstance(data_obj, dict):
        raise HunterApiError('Missing data in response', status_code=response.status_code)
    return data_obj


def _parse_json(response: httpx.Response) -> dict[str, object]:
    """Parse JSON body into a dict."""
    try:
        json_payload = response.json()
    except ValueError as exc:
        raise HunterApiError('Invalid JSON response', status_code=response.status_code) from exc
    if not isinstance(json_payload, dict):
        raise HunterApiError('Unexpected JSON payload', status_code=response.status_code)
    return json_payload


def _error_message(payload: Mapping[str, object]) -> str:
    """Extract an error message from Hunter API payload."""
    errors_obj = payload.get('errors')
    if isinstance(errors_obj, list) and errors_obj:
        first = errors_obj[0]
        if isinstance(first, dict):
            details = first.get('details')
            if isinstance(details, str) and details:
                return details
    return 'Hunter API error'


def _validate_payload(
    parser: Callable[[dict[str, object]], ParsedModel],
    payload: dict[str, object],
) -> ParsedModel:
    """Validate external payload and convert it into typed model."""
    try:
        return parser(payload)
    except ValidationError as exc:
        raise HunterApiError('Unexpected API payload shape') from exc
