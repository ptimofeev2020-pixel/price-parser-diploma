"""Работа с сайтом Gold Apple: Selenium, GIB-подпись и мягкий темп."""

import math
import time
from dataclasses import dataclass

from selenium import webdriver
from selenium.webdriver.chrome.options import Options

CATALOG_URL = "https://goldapple.ru/parfjumerija"
CATEGORY_ID = "1000000007"
CITY_ID = "0c5b2444-70a0-4932-980c-b4dc0d3f02b5"
REGION_ID = CITY_ID
CARDS_PATH = "/front/api/catalog/cards-list?locale=ru"
DETAIL_PATH = (
    "/front/api/catalog/product-card/base/v3?locale=ru"
    f"&cityId={CITY_ID}&regionId={REGION_ID}&itemId={{item_id}}"
)

FETCH_SCRIPT = """
(async () => {
  const done = arguments[arguments.length - 1];
  const requests = arguments[0];
  const concurrency = arguments[1];
  const delay = arguments[2];
  let index = 0;
  const results = new Array(requests.length);
  const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

  async function worker() {
    while (index < requests.length) {
      const i = index++;
      const request = requests[i];
      try {
        const headers = window.gib.getOTTHeaders({
          url: request.path, method: request.method
        });
        const controller = new AbortController();
        const timer = setTimeout(() => controller.abort(), 20000);
        const options = {
          method: request.method,
          credentials: 'include',
          signal: controller.signal,
          headers: Object.assign({}, headers),
        };
        if (request.payload) {
          options.headers['Content-Type'] = 'application/json';
          options.body = JSON.stringify(request.payload);
        }
        const response = await fetch(request.path, options);
        clearTimeout(timer);
        results[i] = {status: response.status, text: await response.text()};
      } catch (error) {
        results[i] = {status: 0, text: String(error)};
      }
      if (delay) await sleep(delay);
    }
  }

  await Promise.all(
    Array.from({length: Math.min(concurrency, requests.length)}, worker)
  );
  done(results);
})();
"""


@dataclass
class FetchResult:
    """Ответ API."""

    status: int
    text: str


class GoldAppleBrowser:
    """Браузер, проходящий анти-бот проверку и подписывающий запросы."""

    def __init__(
        self,
        headless: bool = False,
        timeout: int = 90,
        session_limit: int = 250,
        delay: float = 0.45,
    ) -> None:
        options = Options()
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--window-size=1366,900")
        options.add_argument("--lang=ru-RU")
        if headless:
            options.add_argument("--headless=new")

        self.driver = webdriver.Chrome(options=options)
        script = "Object.defineProperty(navigator,'webdriver',{get:()=>undefined})"
        self.driver.execute_cdp_cmd(
            "Page.addScriptToEvaluateOnNewDocument", {"source": script}
        )
        self.timeout = timeout
        self.session_limit = session_limit
        self.delay = delay
        self.requests_done = 0

    def open_catalog(self) -> None:
        """Открывает каталог и ждёт прохождения проверки устройства."""
        self.driver.get(CATALOG_URL)
        deadline = time.time() + self.timeout
        while time.time() < deadline:
            time.sleep(1)
            title = self.driver.title.lower()
            body = self.driver.execute_script("return document.body.innerText") or ""
            if "checking device" not in title and len(body) > 2000:
                self.requests_done = 0
                return
        raise RuntimeError("Не удалось пройти анти-бот проверку Gold Apple")

    def refresh_session(self, attempts: int = 3) -> None:
        """Перезагружает страницу и получает новую сессию GIB."""
        last_error: Exception | None = None
        for attempt in range(attempts):
            try:
                self.open_catalog()
                return
            except RuntimeError as error:
                last_error = error
                time.sleep(20 * (attempt + 1))
        raise RuntimeError(f"Не удалось обновить сессию: {last_error}")

    def close(self) -> None:
        """Закрывает браузер."""
        self.driver.quit()

    def _raw_fetch(
        self, requests: list[dict], concurrency: int
    ) -> list[FetchResult]:
        raw = self.driver.execute_async_script(
            FETCH_SCRIPT, requests, concurrency, int(self.delay * 1000)
        )
        return [FetchResult(status=item["status"], text=item["text"]) for item in raw]

    def _fetch_many(
        self,
        requests: list[dict],
        concurrency: int = 2,
        retries: int = 3,
        log=None,
    ) -> list[FetchResult]:
        """Выполняет запросы с обновлением сессии и повторами при 403."""
        results: dict[int, FetchResult] = {}
        pending = list(enumerate(requests))

        for attempt in range(retries + 1):
            if not pending:
                break

            position = 0
            while position < len(pending):
                space = max(1, self.session_limit - self.requests_done)
                chunk = pending[position:position + space]
                position += len(chunk)

                batch = [request for _, request in chunk]
                responses = self._raw_fetch(batch, concurrency)
                self.requests_done += len(batch)

                retry: list[tuple[int, dict]] = []
                for (index, request), response in zip(chunk, responses):
                    if response.status == 200:
                        results[index] = response
                    else:
                        retry.append((index, request))

                pending = pending[:position - len(chunk)] + retry + pending[position:]

                if retry and log:
                    log(f"  ошибок в пачке: {len(retry)} (код {responses[0].status})")

                if self.requests_done >= self.session_limit:
                    if log:
                        log("  обновляю сессию анти-бота...")
                    time.sleep(2)
                    self.refresh_session()

            if pending:
                time.sleep(15 * (attempt + 1))
                try:
                    self.refresh_session()
                except RuntimeError as error:
                    if log:
                        log(f"  не удалось обновить сессию: {error}")

        return [
            results.get(index, FetchResult(status=0, text=""))
            for index in range(len(requests))
        ]

    def _list_request(self, page: int) -> dict:
        return {
            "path": CARDS_PATH,
            "method": "POST",
            "payload": {
                "categoryId": CATEGORY_ID,
                "pageNumber": page,
                "pageSize": 24,
                "filters": [],
                "mode": "dynamic",
                "cityId": CITY_ID,
                "cityDistrict": None,
                "geoPolygons": [],
                "regionId": REGION_ID,
            },
        }

    def fetch_catalog(
        self, max_pages: int | None = None, on_batch=None, log=None
    ) -> list[dict]:
        """Собирает карточки товаров из списка категории."""
        first = self._fetch_many([self._list_request(1)], 1, log=log)[0]
        payload = self._parse_json(first)
        if payload is None:
            raise RuntimeError(f"Не удалось получить список товаров: {first.status}")

        data = payload["data"]
        total = data["productCount"]
        per_page = len(data["cards"]) or 20
        pages = max(1, math.ceil(total / per_page))
        if max_pages is not None:
            pages = min(pages, max_pages)

        cards = [card["product"] for card in data["cards"]]
        if on_batch:
            on_batch(1, pages, len(cards))

        for number in range(2, pages + 1):
            result = self._fetch_many([self._list_request(number)], 1, log=log)[0]
            payload = self._parse_json(result)
            if payload:
                cards.extend(card["product"] for card in payload["data"]["cards"])
            if on_batch:
                on_batch(number, pages, len(cards))

        return cards

    def fetch_details(
        self,
        products: list[dict],
        concurrency: int = 2,
        on_batch=None,
        log=None,
    ) -> list[tuple[dict, dict | None]]:
        """Загружает детальные карточки товаров."""
        results: list[tuple[dict, dict | None]] = []
        batch_size = 30

        for start in range(0, len(products), batch_size):
            batch = products[start:start + batch_size]
            requests = [
                {"path": DETAIL_PATH.format(item_id=item["itemId"]), "method": "GET"}
                for item in batch
            ]
            responses = self._fetch_many(requests, concurrency, log=log)
            for item, response in zip(batch, responses):
                payload = self._parse_json(response)
                results.append((item, payload["data"] if payload else None))
            if on_batch:
                on_batch(min(start + batch_size, len(products)), len(products))

        return results

    @staticmethod
    def _parse_json(result: FetchResult) -> dict | None:
        if result.status != 200:
            return None
        try:
            import json

            return json.loads(result.text)
        except (ValueError, TypeError):
            return None
