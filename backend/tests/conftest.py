import pytest

from app.repositories.store import Store


@pytest.fixture
def store() -> Store:
    return Store()


@pytest.fixture
def seeded() -> Store:
    return Store(with_demo_data=True)
