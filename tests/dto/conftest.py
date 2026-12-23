import pytest


@pytest.fixture(autouse=True)
def set_session():
    yield
