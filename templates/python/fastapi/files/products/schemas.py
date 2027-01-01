from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from pydantic.json_schema import SkipJsonSchema

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120, pattern=r"^[^\x00]+$")]
Description = Annotated[str, StringConstraints(max_length=2000, pattern=r"^[^\x00]*$")]
Price = Annotated[float, Field(ge=0, le=999999999.99, multiple_of=0.01, allow_inf_nan=False)]
Quantity = Annotated[int, Field(ge=0, le=2147483647)]
example = dict(name="Notebook", description="A5", price=12.5, quantity=3)


class ReplaceProduct(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, json_schema_extra={"examples": [example]})
    name: Name
    description: Description
    price: Price
    quantity: Quantity


class CreateProduct(ReplaceProduct):
    description: Description = ""


class PatchProduct(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, json_schema_extra={
        "minProperties": 1, "examples": [{"quantity": 3}]
    })
    name: Name | SkipJsonSchema[None] = None
    description: Description | SkipJsonSchema[None] = None
    price: Price | SkipJsonSchema[None] = None
    quantity: Quantity | SkipJsonSchema[None] = None

    @model_validator(mode="after")
    def check_patch(self):
        if not self.model_fields_set or None in self.model_dump(exclude_unset=True).values():
            raise ValueError("Supply one or more fields without nulls")
        return self


class Filters(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    page: int = Field(1, ge=1, le=1000000)
    limit: int = Field(20, ge=1, le=100)
    search: str | None = Field(None, min_length=1, max_length=120)
    min_price: Price | None = None
    max_price: Price | None = None
    in_stock: Literal["true", "false"] | None = None
    sort: Literal["id", "name", "price", "quantity", "created_at", "updated_at"] = "id"
    order: Literal["asc", "desc"] = "asc"

    @model_validator(mode="after")
    def check_range(self):
        if self.max_price is not None and (self.min_price or 0) > self.max_price:
            raise ValueError("max_price must be at least min_price")
        return self
