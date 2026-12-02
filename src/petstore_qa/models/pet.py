from pydantic import Field

from petstore_qa.enums import PetStatus
from petstore_qa.models.common import Contract


class Category(Contract):
    id: int | None = None
    name: str | None = None


class Tag(Contract):
    id: int | None = None
    name: str | None = None


class Pet(Contract):
    id: int | None = None
    name: str
    category: Category | None = None
    photo_urls: list[str] = Field(alias="photoUrls")
    tags: list[Tag] | None = None
    status: PetStatus | None = None

    def to_api(self) -> dict:
        return self.model_dump(by_alias=True, exclude_none=True, mode="json")
