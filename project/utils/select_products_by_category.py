from typing import Iterable

from models.product import Product


def select_products_by_category(products: Iterable[Product], category: str) -> list[Product]:
    result: list[Product] = []
    for p in products:
        if p.category == category:
            result.append(p)
    return result
