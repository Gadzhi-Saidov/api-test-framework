import allure
import pytest
from allure import severity_level as S

from petstore_qa.assertions import check
from petstore_qa.enums import PetStatus
from petstore_qa.fake import factory
from petstore_qa.models import Pet

pytestmark = [pytest.mark.pet, allure.epic("Petstore API"), allure.feature("Pet"), allure.tag("api", "pet")]


@pytest.mark.smoke
@allure.story("[PUT] /pet")
@allure.title("Base positive check: update an existing pet")
@allure.severity(S.CRITICAL)
@allure.description("PUT /pet replaces the pet: new name and status are returned and persisted.")
def test_update_pet(api, created_pet):
    updated = created_pet.model_copy(update={"name": "Renamed", "status": PetStatus.SOLD})

    response = api.pet.update_pet(updated)

    check.status_code(response, 200)
    check.fields(check.model(response, Pet), updated)
    check.fields(check.model(api.pet.get_pet(created_pet.id), Pet), updated)


@allure.story("[PUT] /pet")
@allure.title("Updating an unknown pet returns 404")
@allure.severity(S.NORMAL)
@allure.description("PUT /pet for an id that does not exist must not create a pet silently.")
def test_update_unknown_pet(api):
    response = api.pet.update_pet(factory.pet())

    check.status_code(response, 404)


@allure.story("[POST] /pet/{petId}")
@allure.title("Base positive check: update pet name and status with form data")
@allure.severity(S.NORMAL)
@allure.description("POST /pet/{petId}?name=&status= changes only these two fields.")
def test_update_pet_with_form(api, created_pet):
    response = api.pet.update_with_form(created_pet.id, name="FormName", status=PetStatus.PENDING)

    check.status_code(response, 200)
    pet = check.model(api.pet.get_pet(created_pet.id), Pet)
    check.equal(pet.name, "FormName", "name")
    check.equal(pet.status, PetStatus.PENDING, "status")
    check.equal(pet.photo_urls, created_pet.photo_urls, "photoUrls (unchanged)")


@allure.story("[POST] /pet/{petId}/uploadImage")
@allure.title("Base positive check: upload a pet image")
@allure.severity(S.MINOR)
@allure.description("Binary upload (application/octet-stream) is accepted for an existing pet.")
def test_upload_image(api, created_pet):
    png_header = b"\x89PNG\r\n\x1a\n" + b"\x00" * 64

    response = api.pet.upload_image(created_pet.id, png_header, metadata="qa photo")

    check.status_code(response, 200)
