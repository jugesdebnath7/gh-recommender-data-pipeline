# src/gh_data_pipeline/core/constants.py

"""Project-wide constants."""

# PostgreSQL schemas
CORE_SCHEMA = "core"
COLLABORATIVE_SCHEMA = "collaborative"
CONTEXTUAL_SCHEMA = "contextual"
HYBRID_SCHEMA = "hybrid"
ML_DL_SCHEMA = "ml_dl"

DATABASE_SCHEMAS = (
    CORE_SCHEMA,
    COLLABORATIVE_SCHEMA,
    CONTEXTUAL_SCHEMA,
    HYBRID_SCHEMA,
    ML_DL_SCHEMA,
)

# Collection pipeline names
COLLABORATIVE_PIPELINE = "collaborative"
CONTEXTUAL_PIPELINE = "contextual"
HYBRID_PIPELINE = "hybrid"
ML_DL_PIPELINE = "ml_dl"

PIPELINE_NAMES = (
    COLLABORATIVE_PIPELINE,
    CONTEXTUAL_PIPELINE,
    HYBRID_PIPELINE,
    ML_DL_PIPELINE,
)

# GitHub resource types
USER_RESOURCE = "user"
REPOSITORY_RESOURCE = "repository"
INTERACTION_RESOURCE = "interaction"

# Initial collaborative collection
INITIAL_INTERACTION_TYPES = (
    "star",
)

# API defaults
DEFAULT_GITHUB_PAGE_SIZE = 100
DEFAULT_GITHUB_TIMEOUT = 30
