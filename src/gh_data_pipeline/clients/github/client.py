# src/gh_data_pipeline/clients/github/client.py

from __future__ import annotations

from typing import Any, Optional
from httpx import HTTPTransport

from gh_data_pipeline.core import settings
from gh_data_pipeline.core.exceptions import APITimeoutError
from gh_data_pipeline.core.logging import PipelineLogger
from gh_data_pipeline.core.settings import Settings


class GitHubClient:
    def __init__(
        self,
        settings: Settings,
    ) -> None:
        ...