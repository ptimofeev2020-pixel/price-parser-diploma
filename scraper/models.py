"""Модели данных проекта."""

from dataclasses import dataclass


@dataclass
class Product:
    """Товар, полученный со страницы каталога."""

    title: str
    price: float
    rating: int
    url: str

    def to_row(self) -> list[str | float | int]:
        """Превращает товар в строку для записи в CSV."""
        return [self.title, self.price, self.rating, self.url]
