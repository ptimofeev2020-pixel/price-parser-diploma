"""Точка входа: запуск парсера из командной строки."""

import argparse
import sys
from datetime import datetime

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
    args = argument_parser.parse_args()

    parser = StoreParser()
    products = parser.parse_catalog(max_pages=args.pages)

    filename = f"results/books_{datetime.now():%Y-%m-%d_%H-%M}.csv"
    path = save_to_csv(products, filename)
    print(f"\nСохранено в {path}")

    print_report(products)


if __name__ == "__main__":
    main()
