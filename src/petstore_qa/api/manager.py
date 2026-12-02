import httpx

from petstore_qa.api.pet_api import PetApi
from petstore_qa.api.store_api import StoreApi
from petstore_qa.api.user_api import UserApi
from petstore_qa.base import new_http_client


class ApiManager:
    """Single entry point for tests: api.pet / api.store / api.user share one HTTP connection pool."""

    def __init__(self, http: httpx.Client | None = None) -> None:
        self.http = http or new_http_client()
        self.pet = PetApi(self.http)
        self.store = StoreApi(self.http)
        self.user = UserApi(self.http)

    def close(self) -> None:
        self.http.close()

    def __enter__(self) -> "ApiManager":
        return self

    def __exit__(self, *exc) -> None:
        self.close()
