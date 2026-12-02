from pydantic import BaseModel, ConfigDict


class Contract(BaseModel):
    """Response contract: an unknown field in the response fails the test (extra="forbid")."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class ApiMessage(Contract):
    """Error / info body of the API: {"code": 404, "type": "unknown", "message": "..."}."""

    code: int | None = None
    type: str | None = None
    message: str | None = None
