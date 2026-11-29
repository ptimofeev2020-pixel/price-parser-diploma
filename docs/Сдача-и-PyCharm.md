# 🧰 Сдача проекта: PyCharm и GitHub

## Требования

- Python 3.11+ (у вас 3.13)
- Google Chrome (для Selenium)
- Интернет

## Часть 1. Открыть проект в PyCharm

1. **File → Open…** → папка:
   ```
   C:\Users\Professional\Documents\Проект по умолчанию\price-parser
   ```
2. **Settings → Project → Python Interpreter → Add Interpreter**
   → **System Interpreter** → Python **3.13**.
3. В терминале PyCharm:
   ```bash
   py -3.13 -m pip install -r requirements.txt
   ```
4. Запуск: **Run → Edit Configurations → + → Python**
   - Script: `main.py`
   - Parameters: `--pages 2`
   - Working directory: папка проекта

## Часть 2. Запуск сбора

```bash
py -3.13 main.py --pages 2     # проверка: 40 товаров
py -3.13 main.py               # весь каталог (18 000+ товаров)
```

Итог: `data/goldapple_parfum.csv`
Журнал: `data/products.jsonl` (позволяет продолжить при сбое).

## Часть 3. Тесты и покрытие

```bash
py -3.13 -m pytest --cov --cov-report=term-missing
```

Ожидаемо: **22 passed, TOTAL 100%**.

## Часть 4. GitHub и pull request

Репозиторий:

```
https://github.com/ptimofeev2020-pixel/price-parser-diploma
```

Pull request (ссылка для сдачи):

```
https://github.com/ptimofeev2020-pixel/price-parser-diploma/pull/1
```

### Обновить код в PR

```bash
git add -A
git commit -m "Описание изменений"
git push
```

### Клонирование на другом компьютере

```bash
git clone https://github.com/ptimofeev2020-pixel/price-parser-diploma.git
cd price-parser-diploma
py -3.13 -m pip install -r requirements.txt
py -3.13 main.py --pages 2
py -3.13 -m pytest --cov
```

## Часть 5. Что сдавать

| Артефакт | Где |
|---|---|
| Ссылка на pull request | GitHub → Pull requests |
| Код | ветка `feature/filters-and-defense-materials` |
| CSV-выгрузка | `data/goldapple_parfum.csv` (приложен к README) |
| README с инструкцией | `README.md` |
| Презентация | `docs/Презентация-защита.pptx` |
| Речь | `docs/Речь-на-защиту.md` |
| Бизнес-кейс | `Защита-и-бизнес-кейс.md` |
| Скриншоты | `docs/screenshots/` |

## Часть 6. Дистанционная защита

Запишите видео 10–12 минут по тексту `docs/Речь-на-защиту.md`,
показывая запуск `py main.py --pages 2`, открытие CSV в Excel и
`pytest --cov`. Загрузите видео вместе со ссылкой на PR.
