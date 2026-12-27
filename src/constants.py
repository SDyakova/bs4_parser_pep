"""Константы проекта парсинга документации Python и PEP."""
from pathlib import Path

BASE_DIR = Path(__file__).parent

MAIN_DOC_URL = 'https://docs.python.org/3/'
WHATS_NEW_URL = f'{MAIN_DOC_URL}whatsnew/'
DOWNLOADS_URL = f'{MAIN_DOC_URL}download.html'
PEP_URL = 'https://peps.python.org/numerical/'
PDF_A4_LINK = 'pdf-a4.zip'
ENCODING = 'utf-8'

LOGS_DIR = BASE_DIR / 'logs'
LOG_FILE = LOGS_DIR / 'parser.log'
DOWNLOADS_DIR_NAME = 'downloads'
RESULTS_DIR_NAME = 'results'

DATETIME_FORMAT = '%Y-%m-%d_%H-%M-%S'
LOG_FORMAT = '"%(asctime)s - [%(levelname)s] - %(message)s"'
DT_FORMAT = '%d.%m.%Y %H:%M:%S'

VERSION_PATTERN = r'Python (?P<version>\d\.\d+) \((?P<status>.*)\)'

MODE_HELP = 'Режимы работы парсера'
CLEAR_CACHE_HELP = 'Очистка кеша'
OUTPUT_HELP = 'Дополнительные способы вывода данных'

WHATS_NEW_HEADER = ('Ссылка на статью', 'Заголовок', 'Редактор, автор')
LATEST_VERSIONS_HEADER = ('Ссылка на документацию', 'Версия', 'Статус')
PEP_HEADER = ('Статус', 'Количество')

EXPECTED_STATUS = {
    'A': ('Active', 'Accepted'),
    'D': ('Deferred',),
    'F': ('Final',),
    'P': ('Provisional',),
    'R': ('Rejected',),
    'S': ('Superseded',),
    'W': ('Withdrawn',),
    '': ('Draft', 'Active'),
}
