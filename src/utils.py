"""Общие функции загрузки страниц и поиска тегов."""
from bs4 import BeautifulSoup
from requests import RequestException

from constants import ENCODING
from exceptions import ParserFindTagException, ParserRequestException


def get_response(session, url, encoding=ENCODING):
    """Загрузить страницу и вернуть ответ в заданной кодировке."""
    try:
        response = session.get(url)
    except RequestException as error:
        raise ParserRequestException(
            f'Возникла ошибка при загрузке страницы {url}'
        ) from error
    response.encoding = encoding
    return response


def get_soup(session, url, encoding=ENCODING):
    """Загрузить страницу и вернуть разобранное DOM-дерево."""
    response = get_response(session, url, encoding=encoding)
    return BeautifulSoup(response.text, features='lxml')


def find_tag(soup, tag, attrs=None):
    """Найти тег или выбросить ParserFindTagException."""
    searched_tag = soup.find(tag, attrs=(attrs or {}))
    if searched_tag is None:
        error_msg = f'Не найден тег {tag} {attrs}'
        raise ParserFindTagException(error_msg)
    return searched_tag
