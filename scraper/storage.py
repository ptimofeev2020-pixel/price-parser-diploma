"""Сохранение результатов в файлы."""

import csv
from pathlib import Path

from .models import Product

HEADER = ["Название", "Цена", "Рейтинг", "Ссылка"]


def save_to_csv(products: list[Product], path: str | Path) -> Path:
    """Сохраняет список товаров в CSV (разделитель ';', Excel-совместимо)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(HEADER)
        for product in products:
            writer.writerow(product.to_row())

    return path
