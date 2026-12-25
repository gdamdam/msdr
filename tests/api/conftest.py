import pytest

from msdr.api import app as app_module


@pytest.fixture(autouse=True)
def _allow_test_client_hosts(monkeypatch):
    """httpx uses base_url "http://test" and TestClient sends "testserver";
    production never accepts either name."""
    monkeypatch.setattr(
        app_module, "_ALLOWED_HOSTNAMES", app_module._ALLOWED_HOSTNAMES | {"test", "testserver"}
    )
