from collections.abc import Iterator
from pathlib import Path

from flights_catalog.exceptions import DuplicateIdError, NotFoundError
from flights_catalog.models import FlightRoute


class Catalog:
    def __init__(self, autosave_path: str | Path | None = None) -> None:
        self._data: dict[str, FlightRoute] = {}
        self._autosave_path: str | Path | None = autosave_path

    def _save_if_needed(self) -> None:
        """Автоматически сохраняет каталог, если указан путь"""
        if self._autosave_path:
            from flights_catalog.json_storage import save_catalog

            save_catalog(self, self._autosave_path)

    def add(self, item: FlightRoute) -> None:
        """Добавляет рейс в каталог"""
        if item.id in self._data:
            raise DuplicateIdError(f"Рейс с ID {item.id} уже существует")
        self._data[item.id] = item
        self._save_if_needed()

    def get(self, item_id: str) -> FlightRoute:
        """Возвращает рейс по ID"""
        if item_id not in self._data:
            raise NotFoundError(f"Рейс с ID {item_id} не найден")
        return self._data[item_id]

    def remove(self, item_id: str) -> None:
        """Удаляет рейс по ID"""
        if item_id not in self._data:
            raise NotFoundError(f"Невозможно удалить: рейс {item_id} не найден")
        del self._data[item_id]
        self._save_if_needed()

    def find_by_category(self, category: str) -> list[FlightRoute]:
        """Ищет рейсы по точной категории"""
        result: list[FlightRoute] = []
        for route in self._data.values():
            if route.category == category:
                result.append(route)
        return result

    def find_by_name(self, query: str) -> list[FlightRoute]:
        """Ищет рейсы по имени без учета регистра"""
        result: list[FlightRoute] = []
        search_query = query.lower()
        for route in self._data.values():
            if search_query in route.name.lower():
                result.append(route)
        return result

    def __len__(self) -> int:
        return len(self._data)

    def __contains__(self, item_id: str) -> bool:
        return item_id in self._data

    def __iter__(self) -> Iterator[FlightRoute]:
        """Перебор рейсов в порядке их добавления"""
        return iter(self._data.values())
