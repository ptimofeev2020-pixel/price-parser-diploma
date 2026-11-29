"""Точка входа: запуск парсера из командной строки."""

import argparse
import sys
from datetime import datetime

from scraper.filters import filter_products, sort_products
from scraper.parser import StoreParser
from scraper.report import print_report
from scraper.storage import save_to_csv

# Чтобы русский текст и символы (★) корректно печатались в консоли Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main() -> None:
    """Разбирает аргументы командной строки и запускает сбор данных."""
    argument_parser = argparse.ArgumentParser(
        description="Парсер каталога книжного магазина (учебный проект)"
    )
    argument_parser.add_argument(
        "--pages",
        type=int,
        default=5,
        help="Сколько страниц каталога обработать (по умолчанию 5)",
    )
    argument_parser.add_argument(
        "--min-price",
        type=float,
        default=None,
        help="Показывать товары не дешевле указанной цены",
    )
    argument_parser.add_argument(
        "--min-rating",
        type=int,
        choices=range(1, 6),
        default=None,
        help="Показывать товары с рейтингом не ниже указанного (1-5)",
    )
    argument_parser.add_argument(
        "--sort",
        choices=["price", "-price", "rating"],
        default=None,
        help="Сортировка: price (дешёвые), -price (дорогие), rating",
    )
    args = argument_parser.parse_args()

    parser = StoreParser()
    products = parser.parse_catalog(max_pages=args.pages)

    products = filter_products(
        products, min_price=args.min_price, min_rating=args.min_rating
    )
    products = sort_products(products, args.sort)

    filename = f"results/books_{datetime.now():%Y-%m-%d_%H-%M}.csv"
    path = save_to_csv(products, filename)
    print(f"\nСохранено в {path}")

    print_report(products)


if __name__ == "__main__":
    main()
