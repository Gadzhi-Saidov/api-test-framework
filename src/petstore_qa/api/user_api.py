import allure
import httpx

from petstore_qa.base import BaseApiClient
from petstore_qa.enums import Endpoint
from petstore_qa.models import User


class UserApi(BaseApiClient):
    @allure.step("Create a user")
    def create_user(self, user: User | dict) -> httpx.Response:
        body = user.to_api() if isinstance(user, User) else user
        return self.request(Endpoint.CREATE_USER, json_body=body)

    @allure.step("Create users with a list")
    def create_with_list(self, users: list[User]) -> httpx.Response:
        return self.request(Endpoint.CREATE_USERS_WITH_LIST, json_body=[u.to_api() for u in users])

    @allure.step("Log in as {username}")
    def login(self, username: str, password: str) -> httpx.Response:
        return self.request(Endpoint.LOGIN, params={"username": username, "password": password})

    @allure.step("Log out")
    def logout(self) -> httpx.Response:
        return self.request(Endpoint.LOGOUT)

    @allure.step("Get user {username}")
    def get_user(self, username: str) -> httpx.Response:
        return self.request(Endpoint.GET_USER, path_params={"username": username})

    @allure.step("Update user {username}")
    def update_user(self, username: str, user: User | dict) -> httpx.Response:
        body = user.to_api() if isinstance(user, User) else user
        return self.request(Endpoint.UPDATE_USER, path_params={"username": username}, json_body=body)

    @allure.step("Delete user {username}")
    def delete_user(self, username: str) -> httpx.Response:
        return self.request(Endpoint.DELETE_USER, path_params={"username": username})
