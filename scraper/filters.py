"""Фильтрация и сортировка собранных товаров."""

from .models import Product


def filter_products(
    products: list[Product],
    min_price: float | None = None,
    min_rating: int | None = None,
) -> list[Product]:
    """Оставляет товары не дешевле min_price и с рейтингом не ниже min_rating."""
    result = products

    if min_price is not None:
        result = [product for product in result if product.price >= min_price]

    if min_rating is not None:
        result = [product for product in result if product.rating >= min_rating]

    return result


def sort_products(products: list[Product], key: str | None) -> list[Product]:
    """Сортирует товары: 'price' (дешёвые), '-price' (дорогие), 'rating'."""
    if key == "price":
        return sorted(products, key=lambda product: product.price)
    if key == "-price":
        return sorted(products, key=lambda product: product.price, reverse=True)
    if key == "rating":
        return sorted(products, key=lambda product: product.rating, reverse=True)
    return products
