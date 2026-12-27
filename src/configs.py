"""Конфигурация аргументов командной строки и логирования."""
import argparse
import logging
from logging.handlers import RotatingFileHandler

from constants import (
    CLEAR_CACHE_HELP,
    DT_FORMAT,
    ENCODING,
    LOG_FILE,
    LOG_FORMAT,
    LOGS_DIR,
    MODE_HELP,
    OUTPUT_HELP,
)


def configure_argument_parser(available_modes):
    """Настроить парсер аргументов командной строки."""
    parser = argparse.ArgumentParser(description='Парсер документации Python')
    parser.add_argument(
        'mode',
        choices=available_modes,
        help=MODE_HELP
    )
    parser.add_argument(
        '-c',
        '--clear-cache',
        action='store_true',
        help=CLEAR_CACHE_HELP
    )
    parser.add_argument(
        '-o',
        '--output',
        choices=('pretty', 'file'),
        help=OUTPUT_HELP
    )
    return parser


def configure_logging():
    """Настроить запись логов в файл с ротацией и в терминал."""
    LOGS_DIR.mkdir(exist_ok=True)
    rotating_handler = RotatingFileHandler(
        LOG_FILE, maxBytes=10 ** 6, backupCount=5, encoding=ENCODING
    )
    logging.basicConfig(
        datefmt=DT_FORMAT,
        format=LOG_FORMAT,
        level=logging.INFO,
        handlers=(rotating_handler, logging.StreamHandler())
    )
