from typing import Annotated

from fastapi import APIRouter, Path, Query, Request, Response

import documentation as docs
from responses import Collection, Result
from .schemas import CreateProduct, Filters, PatchProduct, ReplaceProduct

prefix = "/api/v1/products"
collection_methods = "GET, HEAD, POST, OPTIONS"
item_methods = "GET, HEAD, PUT, PATCH, DELETE, OPTIONS"
router = APIRouter(prefix=prefix, tags=["Products"])
ProductId = Annotated[int, Path(ge=1, le=9007199254740991)]
ListQuery = Annotated[Filters, Query()]


@router.get("", responses=docs.success("Products retrieved successfully", collection=True))
def list_products(request: Request, query: ListQuery) -> Collection:
    items, pagination = request.app.state.products.list(query)
    return Collection(message="Products retrieved successfully", data=items, pagination=pagination)


@router.head("", response_class=Response, responses=docs.head(422))
def collection_headers(request: Request, query: ListQuery):
    return Response(content=list_products(request, query).model_dump_json(), media_type="application/json")


@router.options("", status_code=204, responses=docs.options)
def collection_options():
    return Response(status_code=204, headers={"Allow": collection_methods})


@router.post("", status_code=201, responses=docs.success("Product created successfully", 400, 409, status=201))
def create_product(request: Request, body: CreateProduct, response: Response) -> Result:
    item = request.app.state.products.create(body)
    response.headers["Location"] = f"{prefix}/{item.id}"
    return Result(message="Product created successfully", data=item)


@router.get("/{id}", responses=docs.success("Product retrieved successfully", 404))
def get_product(request: Request, id: ProductId) -> Result:
    return Result(message="Product retrieved successfully", data=request.app.state.products.get(id))


@router.head("/{id}", response_class=Response, responses=docs.head(404, 422))
def product_headers(request: Request, id: ProductId):
    return Response(content=get_product(request, id).model_dump_json(), media_type="application/json")


@router.options("/{id}", status_code=204, responses=docs.options)
def product_options(id: ProductId):
    return Response(status_code=204, headers={"Allow": item_methods})


@router.put("/{id}", responses=docs.success("Product updated successfully", 400, 404, 409))
def replace_product(request: Request, id: ProductId, body: ReplaceProduct) -> Result:
    return Result(message="Product updated successfully", data=request.app.state.products.update(id, body))


@router.patch("/{id}", responses=docs.success("Product updated successfully", 400, 404, 409))
def patch_product(request: Request, id: ProductId, body: PatchProduct) -> Result:
    return Result(message="Product updated successfully", data=request.app.state.products.update(id, body))


@router.delete("/{id}", status_code=204, responses=docs.errors(404, 422))
def delete_product(request: Request, id: ProductId):
    request.app.state.products.remove(id)
    return Response(status_code=204)
