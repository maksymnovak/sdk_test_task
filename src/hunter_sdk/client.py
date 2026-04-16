"""API client."""

from __future__ import annotations

from typing import Mapping, cast

import httpx

from hunter_sdk.config import HunterConfig
from hunter_sdk.exceptions import HunterApiError
from hunter_sdk.models import Account, DomainSearch, EmailVerification

HTTP_ERROR_STATUS = 400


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

    def email_verifier(self, *, email: str) -> EmailVerification:
        """Validate an email via Hunter.io."""
        payload = _get_data(self._client, self.config.api_key, '/email-verifier', {'email': email})
        return cast(EmailVerification, payload)

    def domain_search(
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
        payload = _get_data(self._client, self.config.api_key, '/domain-search', query)
        return cast(DomainSearch, payload)

    def account(self) -> Account:
        """Fetch account information."""
        payload = _get_data(self._client, self.config.api_key, '/account', {})
        return cast(Account, payload)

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
) -> Mapping[str, object]:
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
    return cast(Mapping[str, object], data_obj)


def _parse_json(response: httpx.Response) -> Mapping[str, object]:
    """Parse JSON body into a dict."""
    try:
        json_payload = response.json()
    except ValueError as exc:
        raise HunterApiError('Invalid JSON response', status_code=response.status_code) from exc
    if not isinstance(json_payload, dict):
        raise HunterApiError('Unexpected JSON payload', status_code=response.status_code)
    return cast(Mapping[str, object], json_payload)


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
