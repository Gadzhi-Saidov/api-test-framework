from datetime import datetime

from pydantic import Field, RootModel

from petstore_qa.enums import OrderStatus
from petstore_qa.models.common import Contract


class Order(Contract):
    id: int | None = None
    pet_id: int | None = Field(default=None, alias="petId")
    quantity: int | None = Field(default=None, ge=0)
    ship_date: datetime | None = Field(default=None, alias="shipDate")
    status: OrderStatus | None = None
    complete: bool | None = None

    def to_api(self) -> dict:
        return self.model_dump(by_alias=True, exclude_none=True, mode="json")


class Inventory(RootModel[dict[str, int]]):
    """Map "status -> number of pets"; every count must be a non-negative integer."""

    def count(self, status: str) -> int:
        return self.root.get(status, 0)
