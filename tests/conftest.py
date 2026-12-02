from collections.abc import Iterator

import pytest

from petstore_qa.api import ApiManager
from petstore_qa.assertions import check
from petstore_qa.base import tracker
from petstore_qa.config import settings
from petstore_qa.fake import factory
from petstore_qa.models import Pet, User


@pytest.fixture(scope="session")
def api() -> Iterator[ApiManager]:
    with ApiManager() as manager:
        yield manager


@pytest.fixture
def created_pet(api: ApiManager) -> Iterator[Pet]:
    """A fresh pet created through the API (precondition) and deleted after the test."""
    pet = factory.pet()
    response = api.pet.add_pet(pet)
    check.status_code(response, 200)
    yield check.model(response, Pet)
    api.pet.delete_pet(pet.id)


@pytest.fixture
def created_user(api: ApiManager) -> Iterator[User]:
    user = factory.user()
    check.status_code(api.user.create_user(user), 200)
    yield user
    api.user.delete_user(user.username)


def pytest_sessionfinish(session):
    """Every worker saves the endpoints it called; scripts/swagger_coverage.py builds the report."""
    tracker.dump(settings.coverage_dir)
