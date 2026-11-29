"""Текстовый отчёт по собранным данным."""

from .models import Product


def print_report(products: list[Product]) -> None:
    """Выводит статистику по ценам и топ-5 самых дорогих товаров."""
    if not products:
        print("Нет данных для отчёта")
        return

    prices = [product.price for product in products]

    print("\n=== ОТЧЁТ ===")
    print(f"Всего товаров: {len(products)}")
    print(f"Минимальная цена: {min(prices):.2f}")
    print(f"Максимальная цена: {max(prices):.2f}")
    print(f"Средняя цена: {sum(prices) / len(prices):.2f}")

    print("\nТоп-5 самых дорогих:")
    for product in sorted(products, key=lambda item: item.price, reverse=True)[:5]:
        print(f"  {product.price:7.2f} | {product.rating}★ | {product.title}")
