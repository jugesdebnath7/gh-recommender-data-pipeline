# src/gh_data_pipeline/core/config_loader.py

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

import yaml

from gh_data_pipeline.core.exceptions import ConfigurationError
from gh_data_pipeline.core.settings import get_settings


# =========================================================
# Supported pipelines
# =========================================================

SUPPORTED_PIPELINES = {
    "collaborative",
    "contextual",
    "hybrid",
    "ml_dl",
}


SUPPORTED_ENVIRONMENTS = {
    "development",
    "staging",
    "production",
}


# =========================================================
# Configuration merging
# =========================================================

def deep_merge(
    base: dict[str, Any],
    override: dict[str, Any],
) -> dict[str, Any]:
    """
    Recursively merge two dictionaries.

    Override values take precedence over base values.
    """

    merged = deepcopy(base)

    for key, value in override.items():

        if (
            key in merged
            and isinstance(merged[key], dict)
            and isinstance(value, dict)
        ):
            merged[key] = deep_merge(
                merged[key],
                value,
            )

        else:
            merged[key] = deepcopy(value)

    return merged


# =========================================================
# YAML configuration loading
# =========================================================

def load_yaml_config(
    path: Path,
) -> dict[str, Any]:
    """Load and validate a YAML configuration file."""

    if not path.exists():
        raise ConfigurationError(
            message=f"Configuration file does not exist: {path}",
            details={
                "path": str(path),
            },
        )

    if not path.is_file():
        raise ConfigurationError(
            message=f"Configuration path is not a file: {path}",
            details={
                "path": str(path),
            },
        )

    try:
        with path.open("r", encoding="utf-8") as file:
            config = yaml.safe_load(file)

    except yaml.YAMLError as exc:
        raise ConfigurationError(
            message=f"Invalid YAML configuration: {path}",
            details={
                "path": str(path),
            },
        ) from exc

    except OSError as exc:
        raise ConfigurationError(
            message=f"Unable to read configuration file: {path}",
            details={
                "path": str(path),
                "reason": str(exc),
            },
        ) from exc

    if config is None:
        return {}

    if not isinstance(config, dict):
        raise ConfigurationError(
            message=f"Configuration must contain a YAML mapping: {path}",
            details={
                "path": str(path),
            },
        )

    return config


# =========================================================
# Pipeline configuration loader
# =========================================================

def load_pipeline_config(
    pipeline_name: str,
    config_dir: Path | str = "configs",
    environment: str | None = None,
) -> dict[str, Any]:
    """
    Load merged configuration for an individual pipeline.

    Merge precedence:
        1. base.yaml
        2. environment-specific YAML
        3. pipeline-specific YAML
    """

    # -----------------------------------------------------
    # Validate pipeline
    # -----------------------------------------------------

    if pipeline_name not in SUPPORTED_PIPELINES:
        raise ConfigurationError(
            message=f"Unsupported pipeline: {pipeline_name}",
            details={
                "pipeline": pipeline_name,
                "supported_pipelines": sorted(
                    SUPPORTED_PIPELINES
                ),
            },
        )

    # -----------------------------------------------------
    # Resolve environment
    # -----------------------------------------------------

    if environment is None:
        environment = get_settings().env

    if environment not in SUPPORTED_ENVIRONMENTS:
        raise ConfigurationError(
            message=f"Unsupported environment: {environment}",
            details={
                "environment": environment,
                "supported_environments": sorted(
                    SUPPORTED_ENVIRONMENTS
                ),
            },
        )

    # -----------------------------------------------------
    # Resolve configuration directory
    # -----------------------------------------------------

    config_dir = Path(config_dir)

    if not config_dir.is_absolute():
        project_root = Path(__file__).resolve().parents[3]
        config_dir = project_root / config_dir

    # -----------------------------------------------------
    # Load individual configurations
    # -----------------------------------------------------

    base_config = load_yaml_config(
        config_dir / "base.yaml"
    )

    environment_config = load_yaml_config(
        config_dir / f"{environment}.yaml"
    )

    pipeline_config = load_yaml_config(
        config_dir / "collection" / f"{pipeline_name}.yaml"
    )

    # -----------------------------------------------------
    # Merge configurations
    # -----------------------------------------------------

    merged_config = deep_merge(
        base_config,
        environment_config,
    )

    merged_config = deep_merge(
        merged_config,
        pipeline_config,
    )

    return merged_config
