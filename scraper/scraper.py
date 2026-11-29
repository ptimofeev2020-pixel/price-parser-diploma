"""Оркестрация сбора данных Gold Apple."""

from .browser import GoldAppleBrowser
from .models import Product
from .parser import build_product
from .storage import CardCache, ProgressStorage


class GoldAppleScraper:
    """Собирает товары раздела «Парфюмерия» и сохраняет прогресс."""

    def __init__(
        self,
        browser: GoldAppleBrowser,
        storage: ProgressStorage,
        concurrency: int = 8,
        log=print,
        card_cache: CardCache | None = None,
    ) -> None:
        self.browser = browser
        self.storage = storage
        self.concurrency = concurrency
        self.log = log
        self.card_cache = card_cache

    def _fetch_all_cards(self, max_pages: int | None) -> dict[str, dict]:
        """Обходит все подкатегории и возвращает карточки без дублей."""
        subcategories = self.browser.fetch_subcategories(log=self.log)
        self.log(f"Подкатегорий: {len(subcategories)}")

        cards_by_id: dict[str, dict] = {}
        for number, subcategory in enumerate(subcategories, start=1):
            self.log(
                f"Список {number}/{len(subcategories)}: {subcategory['title']}"
            )
            cards = self.browser.fetch_category_cards(
                subcategory["id"],
                max_pages=max_pages,
                on_batch=lambda page, pages, count: self.log(
                    f"  страница {page}/{pages}, всего {count}"
                ),
                log=self.log,
            )
            for card in cards:
                cards_by_id.setdefault(str(card["itemId"]), card)
            self.log(f"  уникальных товаров: {len(cards_by_id)}")
        return cards_by_id

    def scrape(self, max_pages: int | None = None) -> list[Product]:
        """Собирает каталог, догружает детали и возвращает все товары."""
        self.log("Открываю каталог Gold Apple...")
        self.browser.open_catalog()

        self.log("Получаю подкатегории...")
        cached = self.card_cache.load() if self.card_cache else []
        if cached:
            self.log(f"Использую кэш карточек: {len(cached)}")
            cards_by_id = {str(card["itemId"]): card for card in cached}
        else:
            cards_by_id = self._fetch_all_cards(max_pages)
            if self.card_cache:
                self.card_cache.save(list(cards_by_id.values()))

        known = self.storage.load_ids()
        new_cards = [
            card for item_id, card in cards_by_id.items() if item_id not in known
        ]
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
