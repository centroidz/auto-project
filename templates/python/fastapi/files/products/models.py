from dataclasses import dataclass
from decimal import Decimal


def cents(price: float) -> int:
    return int(Decimal(str(price)) * 100)


@dataclass(frozen=True)
class Product:
    id: int
    name: str
    description: str
    price: float
    quantity: int
    created_at: str
    updated_at: str
