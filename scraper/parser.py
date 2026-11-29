"""Основная логика парсинга каталога."""

import re
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from .models import Product

BASE_URL = "https://books.toscrape.com/"
CATALOG_URL = "https://books.toscrape.com/catalogue/page-1.html"

# Соответствие названий рейтинга в HTML и чисел
RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}


class StoreParser:
    """Загружает страницы магазина и извлекает товары."""

    def __init__(self, base_url: str = BASE_URL, delay: float = 0.5) -> None:
        self.base_url = base_url
        self.delay = delay
        self.session = requests.Session()
        # Представляемся обычным браузером — вежливость к сайту
        self.session.headers.update(
            {"User-Agent": "Mozilla/5.0 (educational scraping project)"}
        )

    def _get_soup(self, url: str) -> BeautifulSoup:
        """Скачивает страницу и возвращает разобранный HTML."""
        response = self.session.get(url, timeout=10)
        response.raise_for_status()
        response.encoding = "utf-8"
        return BeautifulSoup(response.text, "html.parser")

    @staticmethod
    def _parse_price(text: str) -> float:
        """Превращает '£51.77' в число 51.77.

        Поддерживает разные форматы: '1,234.50' и '1.234,50'.
        """
        cleaned = re.sub(r"[^\d.,]", "", text)

        if "," in cleaned and "." in cleaned:
            # Оба разделителя: тот, что правее, — десятичный
            if cleaned.rfind(",") > cleaned.rfind("."):
                cleaned = cleaned.replace(".", "").replace(",", ".")
            else:
                cleaned = cleaned.replace(",", "")
        else:
            cleaned = cleaned.replace(",", ".")

        return float(cleaned)

    @staticmethod
    def _parse_rating(classes: list[str]) -> int:
        """Достаёт число из классов вида ['star-rating', 'Three']."""
        for name in classes:
            if name in RATING_MAP:
                return RATING_MAP[name]
        return 0

    def parse_page(self, url: str) -> tuple[list[Product], str | None]:
        """Разбирает одну страницу каталога.

        Возвращает список товаров и ссылку на следующую страницу
        (или None, если страниц больше нет).
        """
        soup = self._get_soup(url)
        products: list[Product] = []

        for card in soup.select("article.product_pod"):
            title = card.h3.a["title"]
            price = self._parse_price(card.select_one("p.price_color").get_text())
            rating = self._parse_rating(card.select_one("p.star-rating")["class"])
            link = urljoin(url, card.h3.a["href"])
            products.append(Product(title=title, price=price, rating=rating, url=link))

        next_link = soup.select_one("li.next a")
        next_url = urljoin(url, next_link["href"]) if next_link else None
        return products, next_url

    def parse_catalog(self, max_pages: int | None = None) -> list[Product]:
        """Проходит по каталогу и собирает все товары."""
        url: str | None = CATALOG_URL
        all_products: list[Product] = []
        page = 1

        while url and (max_pages is None or page <= max_pages):
            try:
                products, next_url = self.parse_page(url)
            except requests.RequestException as error:
                print(f"Ошибка на странице {page}: {error}")
                break

            all_products.extend(products)
            print(f"Страница {page}: найдено {len(products)} товаров")

            url = next_url
            page += 1
            time.sleep(self.delay)

        return all_products
