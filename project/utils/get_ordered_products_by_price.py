from typing import Iterable

from models.product import Product


def get_ordered_products_by_price(products: Iterable[Product]) -> list[Product]:
    return sorted(products, key=lambda p: p.get_price(), reverse=True)
