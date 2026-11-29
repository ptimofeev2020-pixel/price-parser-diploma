"""Оркестрация сбора данных Gold Apple."""

from .browser import GoldAppleBrowser
from .models import Product
from .parser import build_product
from .storage import ProgressStorage


class GoldAppleScraper:
    """Собирает товары раздела «Парфюмерия» и сохраняет прогресс."""

    def __init__(
        self,
        browser: GoldAppleBrowser,
        storage: ProgressStorage,
        concurrency: int = 8,
        log=print,
    ) -> None:
        self.browser = browser
        self.storage = storage
        self.concurrency = concurrency
        self.log = log

    def scrape(self, max_pages: int | None = None) -> list[Product]:
        """Собирает каталог, догружает детали и возвращает все товары."""
        self.log("Открываю каталог Gold Apple...")
        self.browser.open_catalog()

        self.log("Собираю список товаров...")
        cards = self.browser.fetch_catalog(
            max_pages=max_pages,
            on_batch=lambda page, pages, count: self.log(
                f"  список: страница {page}/{pages}, товаров {count}"
            ),
            log=self.log,
        )
        self.log(f"Всего карточек в каталоге: {len(cards)}")

        known = self.storage.load_ids()
        new_cards = [card for card in cards if str(card["itemId"]) not in known]
        self.log(f"Новых товаров для загрузки: {len(new_cards)}")

        if new_cards:
            details = self.browser.fetch_details(
                new_cards,
                concurrency=self.concurrency,
                on_batch=lambda done, total: self.log(
                    f"  детали: {done}/{total}"
                ),
                log=self.log,
            )
            for card, detail in details:
                if not detail:
                    self.log(f"  пропуск {card['itemId']}: нет деталей")
                    continue
                product = build_product(card, detail)
                self.storage.append(product, str(card["itemId"]))

        return self.storage.load()
