
from streamlit.testing.v1 import AppTest


def test_aura_application_loads():
    """Verify that the AURA application loads successfully."""

    at = AppTest.from_file("app.py")
    at.run()

    assert not at.exception


def test_aura_application_title():
    """Verify that the application displays the AURA title."""

    at = AppTest.from_file("app.py")
    at.run()

    assert any(
        "AURA" in element.value
        for element in at.title
    )


def test_aura_project_information():
    """Verify that the application displays project information."""

    at = AppTest.from_file("app.py")
    at.run()

    assert any(
        "Project Information" in element.value
        for element in at.header
    )
