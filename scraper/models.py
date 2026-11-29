"""Модели данных проекта."""

from dataclasses import dataclass


@dataclass
class Product:
    """Товар раздела «Парфюмерия» Gold Apple."""

    url: str
    name: str
    price: float
    rating: float | None
    description: str
    usage: str
    country: str

    def to_row(self) -> list[str]:
        """Строка для CSV."""
        rating = "" if self.rating is None else f"{self.rating:g}"
        return [
            self.url,
            self.name,
            f"{self.price:.2f}",
            rating,
            self.description,
            self.usage,
            self.country,
        ]
