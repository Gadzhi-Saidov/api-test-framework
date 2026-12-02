import allure
import pytest
from allure import severity_level as S

from petstore_qa.assertions import check
from petstore_qa.config import settings
from petstore_qa.fake import factory

pytestmark = [
    pytest.mark.pet,
    allure.epic("Petstore API"),
    allure.feature("Pet"),
    allure.story("[DELETE] /pet/{petId}"),
    allure.tag("api", "pet"),
]


@pytest.mark.smoke
@allure.title("Base positive check: delete a pet")
@allure.severity(S.CRITICAL)
@allure.description("A deleted pet is gone: the next GET returns 404.")
def test_delete_pet(api):
    pet = factory.pet()
    check.status_code(api.pet.add_pet(pet), 200)

    response = api.pet.delete_pet(pet.id, api_key=settings.api_key)

    check.status_code(response, 200)
    check.status_code(api.pet.get_pet(pet.id), 404)


@allure.title("Invalid pet id on delete returns 400")
@allure.severity(S.MINOR)
@allure.description("petId must be an integer.")
def test_delete_pet_invalid_id(api):
    response = api.pet.delete_pet("abc")

    check.status_code(response, 400)
