"""Тесты парсера. Работают офлайн — без обращения к интернету."""

from scraper.parser import StoreParser

SAMPLE_HTML = """
<html><body>
<article class="product_pod">
  <h3><a href="catalogue/book_1.html" title="Book One">Book One</a></h3>
  <p class="star-rating Three"></p>
  <p class="price_color">£51.77</p>
</article>
<article class="product_pod">
  <h3><a href="catalogue/book_2.html" title="Book Two">Book Two</a></h3>
  <p class="star-rating Five"></p>
  <p class="price_color">£13.99</p>
</article>
<li class="next"><a href="page-2.html">next</a></li>
</body></html>
"""


class FakeResponse:
    """Поддельный ответ requests — чтобы тесты не ходили в сеть."""

    text = SAMPLE_HTML
    encoding = "utf-8"

    def raise_for_status(self) -> None:
        """Имитация успешного ответа."""


def test_parse_price() -> None:
    """Цена с символом валюты превращается в число."""
    assert StoreParser._parse_price("£51.77") == 51.77
    assert StoreParser._parse_price("£1,234.50") == 1234.50
    assert StoreParser._parse_price("£1.234,50") == 1234.50


def test_parse_rating() -> None:
    """Рейтинг из CSS-классов превращается в число."""
    assert StoreParser._parse_rating(["star-rating", "Three"]) == 3
    assert StoreParser._parse_rating(["star-rating", "Unknown"]) == 0


def test_parse_page(monkeypatch) -> None:
    """Со страницы извлекаются все товары и ссылка на следующую."""
    parser = StoreParser()
    monkeypatch.setattr(
        parser.session, "get", lambda url, timeout=10: FakeResponse()
    )

    products, next_url = parser.parse_page("https://books.toscrape.com/catalogue/page-1.html")

    assert len(products) == 2
    assert products[0].title == "Book One"
    assert products[0].price == 51.77
    assert products[0].rating == 3
    assert products[1].rating == 5
    assert next_url == "https://books.toscrape.com/catalogue/page-2.html"
