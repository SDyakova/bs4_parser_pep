"""Режимы работы парсера документации Python и PEP."""
import logging
import re
from collections import Counter
from urllib.parse import urljoin

import requests_cache
from tqdm import tqdm

from configs import configure_argument_parser, configure_logging
from constants import (
    BASE_DIR,
    DOWNLOADS_DIR_NAME,
    DOWNLOADS_URL,
    EXPECTED_STATUS,
    LATEST_VERSIONS_HEADER,
    MAIN_DOC_URL,
    PDF_A4_LINK,
    PEP_HEADER,
    PEP_URL,
    VERSION_PATTERN,
    WHATS_NEW_HEADER,
    WHATS_NEW_URL,
)
from exceptions import (
    ParserException,
    ParserFindListException,
    ParserFindTagException,
)
from outputs import control_output
from utils import find_tag, get_response, get_soup


def whats_new(session):
    """Собрать информацию из статей о нововведениях в Python."""
    soup = get_soup(session, WHATS_NEW_URL)
    main_div = find_tag(
        soup, 'section', attrs={'id': 'what-s-new-in-python'}
    )
    div_with_ul = find_tag(
        main_div, 'div', attrs={'class': 'toctree-wrapper'}
    )
    sections_by_python = div_with_ul.find_all(
        'li', attrs={'class': 'toctree-l1'}
    )
    results = [WHATS_NEW_HEADER]
    errors = []
    for section in tqdm(sections_by_python):
        try:
            version_a_tag = find_tag(section, 'a')
            version_link = urljoin(WHATS_NEW_URL, version_a_tag['href'])
        except ParserException as error:
            errors.append(str(error))
            continue
        try:
            soup = get_soup(session, version_link)
            h1 = find_tag(soup, 'h1')
            dl = find_tag(soup, 'dl')
        except ParserException as error:
            errors.append(f'{version_link}: {error}')
            continue
        dl_text = dl.text.replace('\n', ' ')
        results.append((version_link, h1.text, dl_text))
    log_errors(errors)
    return results


def latest_versions(session):
    """Собрать ссылки на документацию, версии Python и их статусы."""
    soup = get_soup(session, MAIN_DOC_URL)
    sidebar = find_tag(
        soup, 'div', attrs={'class': 'sphinxsidebarwrapper'}
    )
    ul_tags = sidebar.find_all('ul')
    for ul in ul_tags:
        if 'All versions' in ul.text:
            a_tags = ul.find_all('a')
            break
    else:
        raise ParserFindListException('Не найден список c версиями Python')
    results = [LATEST_VERSIONS_HEADER]
    for a_tag in a_tags:
        link = a_tag['href']
        text_match = re.search(VERSION_PATTERN, a_tag.text)
        if text_match is not None:
            version, status = text_match.groups()
        else:
            version, status = a_tag.text, ''
        results.append((link, version, status))
    return results


def download(session):
    """Скачать архив с документацией Python в директорию downloads."""
    downloads_dir = BASE_DIR / DOWNLOADS_DIR_NAME
    downloads_dir.mkdir(exist_ok=True)
    soup = get_soup(session, DOWNLOADS_URL)
    table = find_tag(soup, 'table', attrs={'class': 'docutils'})
    archive_url = None
    fallback_url = None
    for a_tag in table.find_all('a'):
        href = a_tag.get('href', '')
        if PDF_A4_LINK in href:
            archive_url = urljoin(MAIN_DOC_URL, href)
            break
        elif fallback_url is None and href.endswith('.zip'):
            fallback_url = urljoin(MAIN_DOC_URL, href)
    archive_url = archive_url or fallback_url
    if archive_url is None:
        raise ParserException('Не найдена ссылка на архив с документацией')
    archive_path = downloads_dir / archive_url.split('/')[-1]
    response = get_response(session, archive_url)
    with open(archive_path, 'wb') as file:
        file.write(response.content)
    logging.info(f'Архив был загружен и сохранён: {archive_path}')


def get_pep_link(row):
    """Вернуть абсолютную ссылку на PEP из строки общей таблицы."""
    a_tag = row.find('a', href=True)
    if a_tag is None:
        raise ParserFindTagException(
            'Не найдена ссылка на PEP в строке общей таблицы'
        )
    return urljoin(PEP_URL, a_tag['href'])


def get_card_status(session, pep_link):
    """Получить статус PEP со страницы документа."""
    soup = get_soup(session, pep_link)
    for dt_tag in soup.find_all('dt'):
        if dt_tag.text.replace(':', '').strip() == 'Status':
            dd_tag = dt_tag.find_next_sibling()
            if dd_tag is not None:
                return dd_tag.text.strip()
    raise ParserFindTagException(f'Не найден статус на странице {pep_link}')


def log_errors(errors):
    """Записать в лог накопленные сообщения об ошибках."""
    if errors:
        logging.error('\n'.join(errors))


def log_mismatches(mismatches):
    """Записать в лог информацию о несовпадающих статусах PEP."""
    if not mismatches:
        return
    lines = ['Несовпадающие статусы:']
    for pep_link, card_status, expected_statuses in mismatches:
        lines.append(pep_link)
        lines.append(f'Статус в карточке: {card_status}')
        lines.append(f'Ожидаемые статусы: {list(expected_statuses)}')
    logging.info('\n'.join(lines))


def pep(session):
    """Собрать статистику по статусам PEP."""
    soup = get_soup(session, PEP_URL)
    table = find_tag(soup, 'table', attrs={'class': 'pep-zero-table'})
    status_counter = Counter()
    mismatches = []
    errors = []
    for row in tqdm(table.find_all('tr')):
        status_cell = row.find('td')
        if status_cell is None:
            row_text = ' '.join(row.text.split())
            errors.append(
                f'Не найдена ячейка статуса в строке таблицы: {row_text}'
            )
            continue
        preview_status = status_cell.text[1:]
        expected_statuses = EXPECTED_STATUS.get(preview_status)
        if expected_statuses is None:
            errors.append(
                f'Неизвестный статус в таблице: {preview_status!r}'
            )
            continue
        try:
            pep_link = get_pep_link(row)
            if pep_link.endswith('pep-0000/'):
                continue
            card_status = get_card_status(session, pep_link)
        except ParserException as error:
            errors.append(str(error))
            continue
        status_counter[card_status] += 1
        if card_status not in expected_statuses:
            mismatches.append((pep_link, card_status, expected_statuses))
    log_mismatches(mismatches)
    log_errors(errors)
    results = [PEP_HEADER]
    results.extend(status_counter.most_common())
    results.append(('Total', sum(status_counter.values())))
    return results


MODE_TO_FUNCTION = {
    'whats-new': whats_new,
    'latest-versions': latest_versions,
    'download': download,
    'pep': pep,
}


def main():
    """Запустить парсер в выбранном режиме."""
    try:
        configure_logging()
        logging.info('Парсер запущен!')
        arg_parser = configure_argument_parser(MODE_TO_FUNCTION.keys())
        args = arg_parser.parse_args()
        logging.info(f'Аргументы командной строки: {args}')
        session = requests_cache.CachedSession()
        if args.clear_cache:
            session.cache.clear()
        parser_mode = args.mode
        results = MODE_TO_FUNCTION[parser_mode](session)
        if results is not None:
            control_output(results, args)
    except Exception:
        logging.exception('Возникла ошибка при работе парсера')
    logging.info('Парсер завершил работу.')


if __name__ == '__main__':
    main()
