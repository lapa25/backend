from typing import Iterable

from models.product import Product

def extract_prices(products: Iterable[Product]) -> list[int]:
    prices: list[int] = []
    for p in products:
        prices.append(p.get_price())
    return prices
