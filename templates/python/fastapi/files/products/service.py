from math import ceil

from responses import ApiError, Pagination
from .repository import ProductRepository
from .schemas import CreateProduct, Filters, PatchProduct, ReplaceProduct


def required(result):
    if not result:
        raise ApiError(404, "Product not found")
    return result


class ProductService:
    def __init__(self, repository: ProductRepository):
        self.repository = repository

    def get(self, id: int):
        return required(self.repository.find(id))

    def create(self, body: CreateProduct):
        return self.repository.insert(body.model_dump())

    def update(self, id: int, body: ReplaceProduct | PatchProduct):
        return required(self.repository.update(id, body.model_dump(exclude_unset=True)))

    def remove(self, id: int):
        required(self.repository.remove(id))

    def list(self, query: Filters):
        items, total = self.repository.list(query)
        return items, Pagination(page=query.page, limit=query.limit, total=total,
                                 pages=ceil(total / query.limit))
