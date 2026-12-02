"""Test data factories. Ids are random and large so parallel runs on a shared stand never collide."""

import random
from datetime import UTC, datetime

from faker import Faker

from petstore_qa.enums import OrderStatus, PetStatus
from petstore_qa.models import Category, Order, Pet, Tag, User

fake = Faker()


def unique_id() -> int:
    return random.randint(10**9, 9 * 10**12)


def pet(**overrides) -> Pet:
    data = {
        "id": unique_id(),
        "name": f"{fake.first_name()}-{fake.pyint(100, 999)}",
        "category": Category(id=1, name="Dogs"),
        "photoUrls": [fake.image_url()],
        "tags": [Tag(id=1, name=f"qa-{fake.lexify('????')}")],
        "status": PetStatus.AVAILABLE,
    }
    data.update(overrides)
    return Pet.model_validate(data)


def order(pet_id: int, **overrides) -> Order:
    data = {
        "id": random.randint(1, 10**6),
        "petId": pet_id,
        "quantity": fake.pyint(1, 5),
        "shipDate": datetime.now(UTC).replace(microsecond=0),
        "status": OrderStatus.PLACED,
        "complete": False,
    }
    data.update(overrides)
    return Order.model_validate(data)


def user(**overrides) -> User:
    data = {
        "id": unique_id(),
        "username": f"qa_{fake.user_name()}_{fake.pyint(1000, 9999)}",
        "firstName": fake.first_name(),
        "lastName": fake.last_name(),
        "email": fake.email(),
        "password": fake.password(length=12),
        "phone": fake.msisdn(),
        "userStatus": 1,
    }
    data.update(overrides)
    return User.model_validate(data)
