import allure
import pytest
from allure import severity_level as S

from petstore_qa.assertions import check
from petstore_qa.enums import Endpoint, PetStatus
from petstore_qa.fake import factory
from petstore_qa.models import Pet

pytestmark = [
    pytest.mark.pet,
    allure.epic("Petstore API"),
    allure.feature("Pet"),
    allure.story("[POST] /pet"),
    allure.tag("api", "pet"),
]


@pytest.mark.smoke
@allure.title("Base positive check: add a new pet")
@allure.severity(S.BLOCKER)
@allure.description("A valid pet is created: 200, the body matches the Pet contract and echoes the request.")
def test_add_pet(api):
    pet = factory.pet()

    response = api.pet.add_pet(pet)

    check.status_code(response, 200)
    created = check.model(response, Pet)
    check.fields(created, pet)


@allure.title("Added pet can be read back by id")
@allure.severity(S.CRITICAL)
@allure.description("Persistence check: GET /pet/{petId} returns exactly what POST /pet created.")
def test_added_pet_is_persisted(api, created_pet):
    response = api.pet.get_pet(created_pet.id)

    check.status_code(response, 200)
    check.fields(check.model(response, Pet), created_pet)


@pytest.mark.parametrize("status", list(PetStatus), ids=str)
@allure.title("Pet can be created with status {status}")
@allure.severity(S.NORMAL)
@allure.description("Every value of the status enum from the spec is accepted.")
def test_add_pet_with_each_status(api, status):
    pet = factory.pet(status=status)

    response = api.pet.add_pet(pet)

    check.status_code(response, 200)
    check.equal(check.model(response, Pet).status, status, "status")
    api.pet.delete_pet(pet.id)


@allure.title("Pet with only required fields (name, photoUrls)")
@allure.severity(S.NORMAL)
@allure.description("Optional fields can be omitted: category, tags and status are not required by the spec.")
def test_add_pet_required_fields_only(api):
    pet_id = factory.unique_id()
    body = {"id": pet_id, "name": "minimal", "photoUrls": []}

    response = api.pet.add_pet(body)

    check.status_code(response, 200)
    check.equal(check.model(response, Pet).name, "minimal", "name")
    api.pet.delete_pet(pet_id)


@allure.title("Malformed JSON body returns 400")
@allure.severity(S.NORMAL)
@allure.description("A body that is not valid JSON is rejected with 400 Bad Request.")
def test_add_pet_malformed_json(api):
    response = api.pet.request(Endpoint.ADD_PET, content=b'{"name": "broken", ', headers={"Content-Type": "application/json"})

    check.status_code(response, 400)
