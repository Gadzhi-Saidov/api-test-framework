import allure
import pytest
from allure import severity_level as S

from petstore_qa.assertions import check
from petstore_qa.enums import PetStatus
from petstore_qa.models import Pet

pytestmark = [pytest.mark.pet, allure.epic("Petstore API"), allure.feature("Pet"), allure.tag("api", "pet")]


@pytest.mark.parametrize("status", list(PetStatus), ids=str)
@allure.story("[GET] /pet/findByStatus")
@allure.title("Base positive check: find pets by status {status}")
@allure.severity(S.CRITICAL)
@allure.description("Every pet in the result has the requested status and matches the Pet contract.")
def test_find_by_status(api, status):
    response = api.pet.find_by_status(status)

    check.status_code(response, 200)
    pets = check.model_list(response, Pet)
    with allure.step(f"Check every pet has status {status}"):
        wrong = [p.id for p in pets if p.status != status]
        assert not wrong, f"pets with another status: {wrong}"


@allure.story("[GET] /pet/findByStatus")
@allure.title("Created pet is found by its status")
@allure.severity(S.NORMAL)
@allure.description("Search index is consistent with writes: a new pet appears in findByStatus.")
def test_created_pet_found_by_status(api, created_pet):
    pets = check.model_list(api.pet.find_by_status(created_pet.status), Pet)

    with allure.step(f"Check pet {created_pet.id} is in the result"):
        assert created_pet.id in {p.id for p in pets}


@allure.story("[GET] /pet/findByStatus")
@allure.title("Unknown status returns 400")
@allure.severity(S.NORMAL)
@allure.description("status is an enum (available, pending, sold): any other value is rejected.")
def test_find_by_invalid_status(api):
    response = api.pet.find_by_status("lost")

    check.status_code(response, 400)


@allure.story("[GET] /pet/findByTags")
@allure.title("Base positive check: find pets by tag")
@allure.severity(S.NORMAL)
@allure.description("A pet created with a unique tag is found by that tag.")
def test_find_by_tags(api, created_pet):
    tag = created_pet.tags[0].name

    response = api.pet.find_by_tags([tag])

    check.status_code(response, 200)
    pets = check.model_list(response, Pet)
    with allure.step(f"Check pet {created_pet.id} is found by tag {tag}"):
        assert created_pet.id in {p.id for p in pets}
