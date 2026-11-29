"""Тесты фильтрации и сортировки."""

from scraper.filters import filter_products, sort_products
from scraper.models import Product


def make_products() -> list[Product]:
    """Три товара для проверки фильтров."""
    return [
        Product("Дешёвая", 10.0, 1, "u1"),
        Product("Средняя", 30.0, 3, "u2"),
        Product("Дорогая", 50.0, 5, "u3"),
    ]


def test_filter_by_price() -> None:
    result = filter_products(make_products(), min_price=25.0)
    assert [product.title for product in result] == ["Средняя", "Дорогая"]


def test_filter_by_rating() -> None:
    result = filter_products(make_products(), min_rating=4)
    assert [product.title for product in result] == ["Дорогая"]


def test_sort_by_price_desc() -> None:
    result = sort_products(make_products(), "-price")
    assert [product.price for product in result] == [50.0, 30.0, 10.0]


def test_sort_by_rating() -> None:
    result = sort_products(make_products(), "rating")
    assert [product.rating for product in result] == [5, 3, 1]
