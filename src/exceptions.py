"""Собственные исключения проекта."""


class ParserException(Exception):
    """Базовое исключение парсера."""


class ParserFindTagException(ParserException):
    """Вызывается, когда парсер не может найти тег."""


class ParserFindListException(ParserException):
    """Вызывается, когда парсер не может найти список."""


class ParserRequestException(ParserException):
    """Вызывается, когда не удалось загрузить страницу."""
