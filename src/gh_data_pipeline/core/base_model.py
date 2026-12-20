# src/gh_data_pipeline/core/base_model.py

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class BaseConfigModel(BaseModel):
    """Base model for application configuration."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        validate_assignment=True,
        validate_default=True,
    )