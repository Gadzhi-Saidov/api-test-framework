import allure
import pytest
from allure import severity_level as S

from petstore_qa.assertions import check
from petstore_qa.fake import factory
from petstore_qa.models import Pet

pytestmark = [
    pytest.mark.pet,
    allure.epic("Petstore API"),
    allure.feature("Pet"),
    allure.story("[GET] /pet/{petId}"),
    allure.tag("api", "pet"),
]


@pytest.mark.smoke
@allure.title("Base positive check: get pet by id")
@allure.severity(S.BLOCKER)
@allure.description("An existing pet is returned with 200 and matches the Pet contract.")
def test_get_pet(api, created_pet):
    response = api.pet.get_pet(created_pet.id)

    check.status_code(response, 200)
    pet = check.model(response, Pet)
    check.equal(pet.id, created_pet.id, "id")
    check.response_time(response, 3000)


@allure.title("Unknown pet id returns 404")
@allure.severity(S.CRITICAL)
@allure.description("A pet that was never created is not found.")
def test_get_unknown_pet(api):
    response = api.pet.get_pet(factory.unique_id())

    check.status_code(response, 404)


@pytest.mark.parametrize("pet_id", ["abc", "1.5"], ids=["letters", "float"])
@allure.title("Invalid pet id {pet_id} returns 400")
@allure.severity(S.NORMAL)
@allure.description("petId is int64 in the spec: a non-integer id is a client error.")
def test_get_pet_invalid_id(api, pet_id):
    response = api.pet.get_pet(pet_id)

    check.status_code(response, 400)
