
from streamlit.testing.v1 import AppTest


def test_application_runs_with_configuration():
    at = AppTest.from_file("app.py")
    at.run()

    assert not at.exception

    assert any(
        "AURA" in element.value
        for element in at.title
    )
