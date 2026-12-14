
from streamlit.testing.v1 import AppTest


def test_application_starts_successfully():
    at = AppTest.from_file("app.py")
    at.run()

    assert not at.exception


def test_application_displays_title():
    at = AppTest.from_file("app.py")
    at.run()

    assert any(
        "AURA" in element.value
        for element in at.title
    )


def test_application_displays_project_information():
    at = AppTest.from_file("app.py")
    at.run()

    assert any(
        "Project Information" in element.value
        for element in at.header
    )


def test_application_displays_learning_message():
    at = AppTest.from_file("app.py")
    at.run()

    assert any(
        "MCP" in element.value
        for element in at.info
    )
