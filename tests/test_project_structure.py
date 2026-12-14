
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent

REQUIRED_DIRECTORIES = [
    "aura",
    "aura/config",
    "aura/providers",
    "aura/storage",
    "aura/ui",
    "tests",
    "tests/unit",
    "tests/integration",
    "docs",
    "data",
]

REQUIRED_FILES = [
    "app.py",
    "requirements.txt",
    "README.md",
]


def test_required_directories_exist():
    for directory in REQUIRED_DIRECTORIES:
        assert (PROJECT_ROOT / directory).is_dir(), directory


def test_required_files_exist():
    for file_name in REQUIRED_FILES:
        assert (PROJECT_ROOT / file_name).is_file(), file_name


def test_python_packages_are_initialized():
    packages = [
        "aura",
        "aura/config",
        "aura/providers",
        "aura/storage",
        "aura/ui",
    ]

    for package in packages:
        init_file = PROJECT_ROOT / package / "__init__.py"
        assert init_file.is_file(), str(init_file)
