
import pytest

from aura.storage.json_storage import JSONStorage


def test_storage_directory_created(tmp_path):
    storage_dir = tmp_path / "storage"

    JSONStorage(storage_dir)

    assert storage_dir.exists()


def test_save_json_file(tmp_path):
    storage = JSONStorage(tmp_path)
    data = {"name": "AURA", "phase": 0}

    path = storage.save("project.json", data)

    assert path.exists()


def test_load_json_file(tmp_path):
    storage = JSONStorage(tmp_path)
    data = {"name": "AURA", "phase": 0}

    storage.save("project.json", data)

    assert storage.load("project.json") == data


def test_delete_json_file(tmp_path):
    storage = JSONStorage(tmp_path)
    storage.save("project.json", {"name": "AURA"})

    assert storage.delete("project.json") is True
    assert not (tmp_path / "project.json").exists()


def test_delete_missing_file(tmp_path):
    storage = JSONStorage(tmp_path)

    assert storage.delete("missing.json") is False


def test_load_missing_file(tmp_path):
    storage = JSONStorage(tmp_path)

    with pytest.raises(FileNotFoundError):
        storage.load("missing.json")


def test_invalid_filename_rejected(tmp_path):
    storage = JSONStorage(tmp_path)

    with pytest.raises(ValueError):
        storage.save("../project.json", {"name": "AURA"})


def test_non_json_filename_rejected(tmp_path):
    storage = JSONStorage(tmp_path)

    with pytest.raises(ValueError):
        storage.save("project.txt", {"name": "AURA"})
