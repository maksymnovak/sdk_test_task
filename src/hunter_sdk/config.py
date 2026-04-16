"""SDK configuration and environment loading."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Final

from dotenv import load_dotenv

from hunter_sdk.exceptions import ConfigError

DEFAULT_BASE_URL: Final[str] = 'https://api.hunter.io/v2'


@dataclass(frozen=True, slots=True)
class HunterConfig:
    """Configuration for Hunter.io client."""

    api_key: str
    base_url: str = DEFAULT_BASE_URL
    timeout_seconds: float = 10.0

    @classmethod
    def from_env(cls) -> 'HunterConfig':
        """Load config from `.env`/environment variables."""
        load_dotenv(override=False)
        api_key = os.getenv('HUNTER_API_KEY')
        if not api_key:
            raise ConfigError(
                'Missing HUNTER_API_KEY. Put it into .env or environment variables.',
            )
        return cls(api_key=api_key)
