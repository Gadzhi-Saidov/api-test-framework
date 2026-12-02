import allure
import httpx

from petstore_qa.base import BaseApiClient
from petstore_qa.enums import Endpoint, PetStatus
from petstore_qa.models import Pet


class PetApi(BaseApiClient):
    @allure.step("Add a new pet")
    def add_pet(self, pet: Pet | dict) -> httpx.Response:
        body = pet.to_api() if isinstance(pet, Pet) else pet
        return self.request(Endpoint.ADD_PET, json_body=body)

    @allure.step("Update an existing pet")
    def update_pet(self, pet: Pet | dict) -> httpx.Response:
        body = pet.to_api() if isinstance(pet, Pet) else pet
        return self.request(Endpoint.UPDATE_PET, json_body=body)

    @allure.step("Get pet by id {pet_id}")
    def get_pet(self, pet_id: int | str) -> httpx.Response:
        return self.request(Endpoint.GET_PET, path_params={"petId": pet_id})

    @allure.step("Find pets by status {status}")
    def find_by_status(self, status: PetStatus | str) -> httpx.Response:
        return self.request(Endpoint.FIND_PETS_BY_STATUS, params={"status": str(status)})

    @allure.step("Find pets by tags {tags}")
    def find_by_tags(self, tags: list[str]) -> httpx.Response:
        return self.request(Endpoint.FIND_PETS_BY_TAGS, params={"tags": tags})

    @allure.step("Update pet {pet_id} with form data")
    def update_with_form(self, pet_id: int, name: str | None = None, status: str | None = None) -> httpx.Response:
        params = {k: v for k, v in {"name": name, "status": status}.items() if v is not None}
        return self.request(Endpoint.UPDATE_PET_WITH_FORM, path_params={"petId": pet_id}, params=params)

    @allure.step("Delete pet {pet_id}")
    def delete_pet(self, pet_id: int | str, api_key: str | None = None) -> httpx.Response:
        headers = {"api_key": api_key} if api_key else None
        return self.request(Endpoint.DELETE_PET, path_params={"petId": pet_id}, headers=headers)

    @allure.step("Upload image for pet {pet_id}")
    def upload_image(self, pet_id: int, image: bytes, metadata: str | None = None) -> httpx.Response:
        return self.request(
            Endpoint.UPLOAD_PET_IMAGE,
            path_params={"petId": pet_id},
            params={"additionalMetadata": metadata} if metadata else None,
            content=image,
            headers={"Content-Type": "application/octet-stream"},
        )
