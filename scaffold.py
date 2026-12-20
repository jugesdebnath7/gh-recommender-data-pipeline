# scaffold.py

from pathlib import Path
import logging


# ==================================================
# PROJECT CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent

SRC_DIR = PROJECT_ROOT / "src"
PACKAGE_DIR = SRC_DIR / "gh_data_pipeline"


# ==================================================
# PACKAGE STRUCTURE
# ==================================================

PACKAGE_STRUCTURE = {
    "core": [
        "__init__.py",
        "config.py",
        "logging.py",
        "exceptions.py",
        "constants.py",
    ],

    "clients": {
        "github": [
            "__init__.py",
            "client.py",
            "repositories.py",
            "users.py",
            "interactions.py",
        ],
    },

    "shared": {
        "processing": [
            "__init__.py",
            "normalization.py",
            "validation.py",
        ],
    },

    "collections": {
        "collaborative": {
            "collectors": [
                "__init__.py",
                "repository_collector.py",
                "user_collector.py",
                "interaction_collector.py",
            ],
            "processing": [
                "__init__.py",
            ],
            "storage": [
                "__init__.py",
                "interaction_repository.py",
            ],
            "files": [
                "pipeline.py",
            ],
        },

        "contextual": {
            "collectors": [
                "__init__.py",
                "metadata_collector.py",
                "topics_collector.py",
                "readme_collector.py",
            ],
            "processing": [
                "__init__.py",
            ],
            "storage": [
                "__init__.py",
                "repository_metadata_repository.py",
                "repository_content_repository.py",
            ],
            "files": [
                "pipeline.py",
            ],
        },

        "hybrid": {
            "collectors": [
                "__init__.py",
            ],
            "processing": [
                "__init__.py",
            ],
            "storage": [
                "__init__.py",
                "hybrid_feature_repository.py",
            ],
            "files": [
                "pipeline.py",
            ],
        },

        "ml_dl": {
            "collectors": [
                "__init__.py",
            ],
            "processing": [
                "__init__.py",
            ],
            "storage": [
                "__init__.py",
                "training_dataset_repository.py",
            ],
            "files": [
                "pipeline.py",
            ],
        },
    },

    "storage": {
        "postgres": {
            "files": [
                "__init__.py",
                "connection.py",
                "session.py",
                "unit_of_work.py",
            ],

            "models": [
                "__init__.py",
                "base.py",
                "core.py",
                "collaborative.py",
                "contextual.py",
                "hybrid.py",
                "ml_dl.py",
            ],

            "repositories": [
                "__init__.py",
                "user_repository.py",
                "repository_record_store.py",
                "collection_run_repository.py",
            ],
        },
    },

    "orchestration": [
        "__init__.py",
        "runner.py",
        "scheduler.py",
    ],

    "observability": [
        "__init__.py",
        "metrics.py",
        "monitoring.py",
        "healthcheck.py",
    ],
}


# ==================================================
# CONFIGURATION DIRECTORIES
# ==================================================

CONFIG_STRUCTURE = {
    "configs": [
        "base.yaml",
        "development.yaml",
    ],

    "configs/collection": [
        "collaborative.yaml",
        "contextual.yaml",
        "hybrid.yaml",
        "ml_dl.yaml",
    ],
}


# ==================================================
# ROOT-LEVEL DIRECTORIES
# ==================================================

PROJECT_DIRECTORIES = [
    "scripts",
    "migrations",
    "tests/fixtures",
    "tests/unit/clients",
    "tests/unit/collaborative",
    "tests/unit/contextual",
    "tests/unit/hybrid",
    "tests/unit/ml_dl",
    "tests/integration",
    "docs",
    "artifacts",
    ".github/workflows",
]


# ==================================================
# ROOT-LEVEL FILES
# ==================================================

ROOT_FILES = [
    ".env.example",
    ".gitignore",
    ".dockerignore",
    "pyproject.toml",
    "requirements.txt",
    "Dockerfile",
    "docker-compose.yml",
    "README.md",
]


# ==================================================
# SCRIPT FILES
# ==================================================

SCRIPT_FILES = [
    "run_pipeline.py",
    "initialize_db.py",
    "backfill.py",
]


# ==================================================
# TEST FILES
# ==================================================

TEST_FILES = [
    "conftest.py",
    "unit/test_config.py",
    "unit/test_github_client.py",
    "unit/test_database_connection.py",
    "unit/test_models.py",
    "integration/test_postgres.py",
    "integration/test_pipelines.py",
]


# ==================================================
# DOCUMENTATION FILES
# ==================================================

DOC_FILES = [
    "architecture.md",
    "data_dictionary.md",
    "collection_strategy.md",
    "pipeline_flow.md",
]


# ==================================================
# LOGGING CONFIGURATION
# ==================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
)

logger = logging.getLogger(__name__)


# ==================================================
# FILE CREATION HELPER
# ==================================================

def create_file(file_path: Path, content: str = "") -> None:
    """Create a file without overwriting existing content."""

    if file_path.exists():
        logger.info("Already exists: %s", file_path)
        return

    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(content, encoding="utf-8")

    logger.info("Created: %s", file_path)


# ==================================================
# RECURSIVE PACKAGE CREATION
# ==================================================

def create_package_structure(
    base_path: Path,
    structure: dict,
) -> None:
    """Recursively create package directories and Python files."""

    for name, contents in structure.items():

        directory_path = base_path / name
        directory_path.mkdir(parents=True, exist_ok=True)

        create_file(directory_path / "__init__.py")

        if isinstance(contents, dict):

            # Nested directory structure
            for subdirectory, subcontents in contents.items():

                if subdirectory == "files":
                    for filename in subcontents:
                        create_file(directory_path / filename)

                else:
                    create_package_structure(
                        directory_path,
                        {subdirectory: subcontents},
                    )

        else:
            # Flat directory containing Python modules
            for filename in contents:
                create_file(directory_path / filename)


# ==================================================
# PROJECT STRUCTURE CREATION
# ==================================================

def create_project_structure() -> None:
    """Generate the GitHub recommender data pipeline structure."""

    if PROJECT_ROOT.name == ".venv":
        raise RuntimeError(
            "Project root cannot be inside a virtual environment."
        )

    if PROJECT_ROOT == PROJECT_ROOT.parent:
        raise RuntimeError("Invalid project root.")

    try:

        # ------------------------------------------
        # 1. Create source package
        # ------------------------------------------

        PACKAGE_DIR.mkdir(parents=True, exist_ok=True)

        create_file(
            PACKAGE_DIR / "__init__.py",
            '"""GitHub Recommender Data Pipeline."""\n\n'
            '__version__ = "0.1.0"\n',
        )

        create_package_structure(
            PACKAGE_DIR,
            PACKAGE_STRUCTURE,
        )

        # ------------------------------------------
        # 2. Create configuration files
        # ------------------------------------------

        for directory, filenames in CONFIG_STRUCTURE.items():

            directory_path = PROJECT_ROOT / directory
            directory_path.mkdir(parents=True, exist_ok=True)

            for filename in filenames:
                create_file(directory_path / filename)

        # ------------------------------------------
        # 3. Create root-level directories
        # ------------------------------------------

        for directory in PROJECT_DIRECTORIES:

            directory_path = PROJECT_ROOT / directory
            directory_path.mkdir(parents=True, exist_ok=True)

            logger.info("Directory ready: %s", directory_path)

        # ------------------------------------------
        # 4. Create root-level files
        # ------------------------------------------

        for filename in ROOT_FILES:
            create_file(PROJECT_ROOT / filename)

        # ------------------------------------------
        # 5. Create migration placeholder
        # ------------------------------------------

        create_file(
            PROJECT_ROOT / "migrations" / ".gitkeep"
        )

        # ------------------------------------------
        # 6. Create test files
        # ------------------------------------------

        for filename in TEST_FILES:
            create_file(PROJECT_ROOT / "tests" / filename)

        create_file(
            PROJECT_ROOT / "tests" / "__init__.py"
        )

        # ------------------------------------------
        # 7. Create script files
        # ------------------------------------------

        for filename in SCRIPT_FILES:
            create_file(PROJECT_ROOT / "scripts" / filename)

        # ------------------------------------------
        # 8. Create documentation files
        # ------------------------------------------

        for filename in DOC_FILES:
            create_file(PROJECT_ROOT / "docs" / filename)

        # ------------------------------------------
        # 9. Create artifacts placeholder
        # ------------------------------------------

        create_file(
            PROJECT_ROOT / "artifacts" / ".gitkeep"
        )

        # ------------------------------------------
        # 10. Completion message
        # ------------------------------------------

        logger.info("=" * 60)
        logger.info("PROJECT STRUCTURE CREATED SUCCESSFULLY")
        logger.info("Project root: %s", PROJECT_ROOT)
        logger.info("Source package: %s", PACKAGE_DIR)
        logger.info("=" * 60)

    except OSError:
        logger.exception("Failed to create project structure.")
        raise


# ==================================================
# ENTRY POINT
# ==================================================

if __name__ == "__main__":
    create_project_structure()
