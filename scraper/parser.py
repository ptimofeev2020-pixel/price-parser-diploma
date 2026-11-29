"""Разбор данных Gold Apple: регулярные выражения и очистка HTML."""

import html
import re

from .models import Product

TAG_RE = re.compile(r"<[^>]+>")
SPACES_RE = re.compile(r"\s+")
COUNTRY_RE = re.compile(
    r"страна\s+происхождения\s*</strong>\s*<br\s*/?>\s*([^<]+)", re.IGNORECASE
)
ARTICLE_RE = re.compile(r"артикул:\s*(\d+)", re.IGNORECASE)
USAGE_TITLES = ("применение", "способ применения")


def clean_html(value: str) -> str:
    """Убирает теги и лишние пробелы, раскодирует HTML-сущности."""
    if not value:
        return ""
    text = TAG_RE.sub(" ", value)
    text = html.unescape(text)
    return SPACES_RE.sub(" ", text).strip()


def find_section(detail: dict, titles: tuple[str, ...]) -> str:
    """Возвращает HTML-контент секции, чей заголовок совпадает с titles."""
    for section in detail.get("productDescription") or []:
        title = (section.get("text") or "").strip().lower()
        if title in titles:
            return section.get("content") or ""
    return ""


def extract_description(detail: dict) -> str:
    """Описание товара (секция «Описание»)."""
    return clean_html(find_section(detail, ("описание",)))


def extract_usage(detail: dict) -> str:
    """Инструкция по применению."""
    return clean_html(find_section(detail, USAGE_TITLES))


def extract_country(detail: dict) -> str:
    """Страна-производитель из блока «Информация и документы»."""
    for section in detail.get("productDescription") or []:
        content = section.get("content") or ""
        match = COUNTRY_RE.search(content)
        if match:
            return clean_html(match.group(1))
    return ""


def extract_article(detail: dict) -> str:
    """Артикул товара (регулярное выражение по подзаголовку описания)."""
    for section in detail.get("productDescription") or []:
        subtitle = section.get("subtitle") or ""
        match = ARTICLE_RE.search(subtitle)
        if match:
            return match.group(1)
    return str(detail.get("itemId", ""))


def parse_price(card: dict) -> float:
    """Цена товара (актуальная) из карточки списка."""
    price = card.get("price") or {}
    actual = price.get("actual") or price.get("regular") or {}
    amount = actual.get("amount") or 0
    denominator = actual.get("denominator") or 1
    return round(amount / denominator, 2)


def parse_rating(card: dict) -> float | None:
    """Рейтинг пользователей из карточки списка."""
    reviews = card.get("reviews") or {}
    rating = reviews.get("rating")
    return float(rating) if rating is not None else None


def build_product(
    card: dict, detail: dict, base_url: str = "https://goldapple.ru"
) -> Product:
    """Собирает итоговый товар из карточки списка и детальной карточки."""
    brand = (card.get("brand") or "").strip()
    name = (card.get("name") or "").strip()
    full_name = SPACES_RE.sub(" ", f"{brand} {name}").strip()

    url = card.get("url") or ""
    if url.startswith("/"):
        url = base_url + url

    return Product(
        url=url,
        name=full_name,
        price=parse_price(card),
        rating=parse_rating(card),
        description=extract_description(detail),
        usage=extract_usage(detail),
        country=extract_country(detail),
    )
