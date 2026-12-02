from pydantic import Field

from petstore_qa.models.common import Contract


class User(Contract):
    id: int | None = None
    username: str | None = None
    first_name: str | None = Field(default=None, alias="firstName")
    last_name: str | None = Field(default=None, alias="lastName")
    email: str | None = None
    password: str | None = None
    phone: str | None = None
    user_status: int | None = Field(default=None, alias="userStatus")

    def to_api(self) -> dict:
        return self.model_dump(by_alias=True, exclude_none=True, mode="json")
