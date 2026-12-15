from importlib.metadata import version

import mcp


def test_mcp_sdk_is_installed():
    assert mcp is not None


def test_mcp_sdk_version_is_v1():
    installed_version = version("mcp")

    major_version = int(installed_version.split(".")[0])

    assert major_version == 1


def test_mcp_sdk_version_is_supported():
    installed_version = version("mcp")

    assert installed_version