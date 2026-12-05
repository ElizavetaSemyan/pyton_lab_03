class CatalogError(Exception):
    """Общая ошибка каталога"""


class InvalidDataError(CatalogError):
    """Неправильно внесены данные"""


class DuplicateIdError(CatalogError):
    """Такой ID уже существует"""


class NotFoundError(CatalogError):
    """Объект с таким ID не найден"""


class UnsupportedFormatError(CatalogError):
    """Неподдерживаемый формат"""


class BrokenFileError(CatalogError):
    """Файл поврежден"""
