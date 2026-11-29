# 🧰 Сдача проекта: PyCharm и GitHub

## Часть 1. Открыть проект в PyCharm

1. Запустите PyCharm → **File → Open…**
2. Выберите папку:
   ```
   C:\Users\Professional\Documents\Проект по умолчанию\price-parser
   ```
3. Настройте интерпретатор: **File → Settings → Project → Python Interpreter**
   → **Add Interpreter → Add Local Interpreter → System Interpreter**
   → выберите Python **3.13** (он уже установлен).
4. Установите зависимости. Внизу PyCharm откройте вкладку **Terminal** и выполните:
   ```bash
   py -3.13 -m pip install -r requirements.txt
   ```
5. Настройте запуск: **Run → Edit Configurations → + → Python**
   - Name: `parser`
   - Script path: `main.py`
   - Parameters: `--pages 3`
   - Working directory: папка проекта
6. Для тестов: **Run → Edit Configurations → + → Python tests → pytest**
   - Target: `tests`
   - Рабочая директория: папка проекта

> 💡 В PyCharm кодировка консоли UTF-8, поэтому русский текст и «★»
> отображаются корректно.

## Часть 2. GitHub: репозиторий и pull request

Репозиторий уже создан и запушен:

```
https://github.com/ptimofeev2020-pixel/price-parser-diploma
```

Pull request (ссылка для сдачи):

```
https://github.com/ptimofeev2020-pixel/price-parser-diploma/pulls
```

### Если нужно обновить код и запушить изменения

```bash
git add -A
git commit -m "Описание изменений"
git push
```

### Если PR ещё не создан (создание вручную)

1. Зайдите в репозиторий на GitHub.
2. Вкладка **Pull requests** → **New pull request**.
3. **base:** `main` ← **compare:** `feature/filters-and-defense-materials`.
4. Нажмите **Create pull request**, заполните название и описание.
5. Скопируйте ссылку из адресной строки — это и есть сдача работы.

### Клонирование на другом компьютере

```bash
git clone https://github.com/ptimofeev2020-pixel/price-parser-diploma.git
cd price-parser-diploma
py -3.13 -m pip install -r requirements.txt
py -3.13 main.py --pages 3
py -3.13 -m pytest -v
```

## Часть 3. Что сдавать

| Артефакт | Где |
|---|---|
| Ссылка на pull request | GitHub → Pull requests |
| Код проекта | ветка `feature/filters-and-defense-materials` |
| README с инструкцией | `README.md` |
| Презентация | `docs/Презентация-защита.pptx` |
| Текст речи | `docs/Речь-на-защиту.md` |
| Бизнес-кейс | `Защита-и-бизнес-кейс.md` |
| Скриншоты для слайдов | `docs/screenshots/` |

## Часть 4. Если защита дистанционная

Запишите видео на 10–12 минут по тексту `docs/Речь-на-защиту.md`,
показывая экран с запуском парсера и тестами, и загрузите видео вместе
со ссылкой на PR.
