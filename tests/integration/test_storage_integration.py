
from aura.config.settings import load_settings
from aura.storage.json_storage import JSONStorage


def test_configuration_and_json_storage_integration(tmp_path):
    settings = load_settings()

    storage = JSONStorage(tmp_path)

    project_data = {
        "name": settings.app_name,
        "environment": settings.environment,
        "phase": 0,
        "project": "AURA"
    }

    storage.save("project.json", project_data)

    loaded_data = storage.load("project.json")

    assert loaded_data == project_data
    assert loaded_data["project"] == "AURA"
