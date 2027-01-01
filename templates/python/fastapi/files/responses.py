from typing import Literal

from pydantic import BaseModel

from products.models import Product


class ApiError(Exception):
    def __init__(self, status: int, message: str):
        self.status = status
        self.message = message


class Failure(BaseModel):
    success: Literal[False] = False
    message: str
    errors: dict[str, list[str]]


class Result(BaseModel):
    success: Literal[True] = True
    message: str
    data: Product


class Pagination(BaseModel):
    page: int
    limit: int
    total: int
    pages: int


class Collection(BaseModel):
    success: Literal[True] = True
    message: str
    data: list[Product]
    pagination: Pagination
