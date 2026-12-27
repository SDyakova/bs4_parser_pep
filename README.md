# Парсер документации Python и PEP

CLI-утилита для сбора информации с сайта документации Python
(https://docs.python.org/3/) и индекса PEP (https://peps.python.org/).

## Возможности

Программа запускается из командной строки и поддерживает четыре режима:

| Режим | Описание |
|-------|----------|
| `whats-new` | Собирает ссылки на статьи о нововведениях в Python, их заголовки и информацию о редакторах и авторах. |
| `latest-versions` | Собирает ссылки на документацию, номера версий Python и их статусы. |
| `download` | Скачивает архив с документацией Python в директорию `src/downloads`: PDF (A4), а если PDF-ссылки на странице нет — другой доступный zip-архив. |
| `pep` | Собирает данные обо всех PEP, сравнивает статусы со страниц PEP со статусами из общей таблицы и подсчитывает количество PEP в каждом статусе. |

### Режим `pep`

- Данные берутся с числового индекса PEP: https://peps.python.org/numerical/.
  Сам список PEP (PEP 0) не учитывается.
- Статус каждого документа берётся со страницы самого PEP, а не из общей
  таблицы.
- Статус со страницы PEP сравнивается со статусом из общей таблицы;
  несовпадающие статусы записываются в лог:

  ```
  Несовпадающие статусы:
  https://peps.python.org/pep-0401/
  Статус в карточке: April Fool!
  Ожидаемые статусы: ['Rejected']
  ```

- Результат — таблица из двух колонок «Статус» и «Количество». Последняя
  строка — `Total` с общим количеством документов PEP.

## Аргументы командной строки

```
usage: main.py [-h] [-c] [-o {pretty,file}]
               {whats-new,latest-versions,download,pep}

Парсер документации Python

positional arguments:
  {whats-new,latest-versions,download,pep}
                        Режимы работы парсера

optional arguments:
  -h, --help            show this help message and exit
  -c, --clear-cache     Очистка кеша
  -o {pretty,file}, --output {pretty,file}
                        Дополнительные способы вывода данных
```

### Способы вывода результатов

- без аргумента `-o` — построчный вывод в терминал;
- `-o pretty` — таблица в терминале (библиотека PrettyTable);
- `-o file` — запись в csv-файл в директорию `src/results`
  с именем `<режим>_<дата>_<время>.csv`, например
  `pep_2026-12-27_15-31-03.csv`.

## Установка

```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## Запуск

Команды выполняются из корневой директории проекта:

```bash
# Статьи о нововведениях в Python.
python src/main.py whats-new

# Статусы версий Python в виде таблицы в терминале.
python src/main.py latest-versions -o pretty

# Скачать архив с документацией Python.
python src/main.py download

# Собрать статистику по статусам PEP и сохранить её в csv.
python src/main.py pep -o file

# Очистить кеш запросов и повторить парсинг.
python src/main.py pep -c
```

Результаты запросов кэшируются в файле `http_cache.sqlite` в корневой
директории проекта. Логи пишутся в `src/logs/parser.log` и дублируются
в терминал.

### Пример результата режима `pep`

Файл `src/results/pep_2026-12-27_15-31-03.csv`:

| Статус | Количество |
|--------|------------|
| Final | 377 |
| Rejected | 131 |
| Withdrawn | 75 |
| Draft | 53 |
| Active | 37 |
| Deferred | 36 |
| Superseded | 25 |
| Accepted | 13 |
| April Fool! | 1 |
| Provisional | 1 |
| Total | 749 |

## Тесты и линтер

```bash
pytest
flake8 src
```

## Структура проекта

```
bs4_parser_pep
 ├── src/
 │   ├── __init__.py
 │   ├── configs.py      # настройка CLI-аргументов и логирования
 │   ├── constants.py    # константы проекта
 │   ├── exceptions.py   # собственные исключения
 │   ├── main.py         # режимы работы парсера и точка входа
 │   ├── outputs.py      # вывод результатов: терминал, PrettyTable, csv
 │   ├── utils.py        # общие функции загрузки страниц и поиска тегов
 │   ├── downloads/      # скачанные архивы (не хранятся в git)
 │   ├── logs/           # логи (не хранятся в git)
 │   └── results/        # csv-файлы с результатами парсинга
 ├── tests/              # тесты проекта
 ├── .flake8
 ├── .gitignore
 ├── README.md
 ├── pytest.ini
 └── requirements.txt
```

## Используемые библиотеки

- [requests](https://requests.readthedocs.io/) и
  [requests-cache](https://requests-cache.readthedocs.io/) — загрузка
  и кэширование веб-страниц;
- [beautifulsoup4](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
  и [lxml](https://lxml.de/) — разбор HTML;
- [prettytable](https://pypi.org/project/prettytable/) — вывод таблиц
  в терминал;
- [tqdm](https://tqdm.github.io/) — прогресс-бар;
- [pytest](https://docs.pytest.org/) и
  [flake8](https://flake8.pycqa.org/) — тестирование и проверка стиля кода.

