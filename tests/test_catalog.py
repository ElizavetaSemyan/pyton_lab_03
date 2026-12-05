import pytest

from flights_catalog.catalog import Catalog
from flights_catalog.exceptions import (
    BrokenFileError,
    DuplicateIdError,
    InvalidDataError,
    NotFoundError,
    UnsupportedFormatError,
)
from flights_catalog.json_storage import load_catalog, save_catalog
from flights_catalog.models import FlightRoute


def test_create_good_route():
    """Cоздание правильного рейса"""
    route = FlightRoute("SU-1", "Москва - Уфа", "Внутренний", 2026, "A320", 1200)
    assert route.id == "SU-1"
    assert route.distance_km == 1200


def test_catalog_base():
    """Добавление, получение, удаление рейса"""
    catalog = Catalog()
    route = FlightRoute("SU-1", "Москва - Уфа", "Внутренний", 2026, "A320", 1200)

    catalog.add(route)
    assert catalog.get("SU-1").name == "Москва - Уфа"
    assert "SU-1" in catalog

    catalog.remove("SU-1")
    assert len(catalog) == 0
    assert "SU-1" not in catalog


def test_autosave(tmp_path):
    """Проверка автосохранения при добавлении"""
    file_path = tmp_path / "auto.json"
    catalog = Catalog(autosave_path=file_path)
    catalog.add(FlightRoute("SU-2", "Москва - Сочи", "Внутренний", 2026, "B737", 1360))

    assert file_path.exists()
    loaded = Catalog()
    load_catalog(loaded, file_path)
    assert loaded.get("SU-2").name == "Москва - Сочи"


def test_search_and_order():
    """Поиск по категории и имени"""
    cat = Catalog()
    r1 = FlightRoute("1", "Москва - Токио", "Международный", 2026, "B777", 7000)
    r2 = FlightRoute("2", "москва - уфа", "Внутренний", 2026, "A320", 1200)
    cat.add(r1)
    cat.add(r2)

    assert len(cat.find_by_category("Внутренний")) == 1
    assert len(cat.find_by_name("МОСКВА")) == 2
    assert len(cat.find_by_name("Омск")) == 0
    assert list(cat) == [r1, r2]


def test_json_round(tmp_path):
    """Сохранение и загрузка json"""
    cat = Catalog()
    cat.add(FlightRoute("1", "Уфа", "Внутренний", 2026, "A320", 1200))
    file_path = tmp_path / "test_data.json"

    save_catalog(cat, file_path)

    new_cat = Catalog()
    load_catalog(new_cat, file_path)
    assert new_cat.get("1").name == "Уфа"


def test_create_bad_route():
    """Создание недопустимого маршрута"""
    with pytest.raises(InvalidDataError):
        FlightRoute("", "Москва - Уфа", "Внутренний", 2026, "A320", 1200)

    with pytest.raises(InvalidDataError):
        FlightRoute("2", "Москва - Уфа", "Внутренний", -500, "A320", 1200)

    with pytest.raises(InvalidDataError):
        FlightRoute("3", "Москва - Уфа", "Внутренний", 2026, "A320", 0)


def test_catalog_errors():
    """Повторяющийся ID, ошибка при получении/удалении маршрута"""
    cat = Catalog()
    cat.add(FlightRoute("1", "Уфа", "Внутренний", 2026, "A320", 1200))

    with pytest.raises(DuplicateIdError):
        cat.add(FlightRoute("1", "Казань", "Внутренний", 2026, "A320", 800))

    with pytest.raises(NotFoundError):
        cat.get("999")

    with pytest.raises(NotFoundError):
        cat.remove("999")


def test_json_load_errors(tmp_path):
    """Повреждённый JSON и неизвестная версия, проверка после ошибки загрузки"""
    cat = Catalog()
    cat.add(FlightRoute("1", "Оригинал", "Внутренний", 2026, "A320", 1200))

    bad_version_file = tmp_path / "bad_version.json"
    bad_version_file.write_text('{"format_version": 999, "routes": []}', encoding="utf-8")
    with pytest.raises(UnsupportedFormatError):
        load_catalog(cat, bad_version_file)

    broken_file = tmp_path / "broken_data.json"
    broken_file.write_text('{"format_version": 1, "routes": [{"id": "2"}]}', encoding="utf-8")
    with pytest.raises(BrokenFileError):
        load_catalog(cat, broken_file)

    assert len(cat) == 1
    assert cat.get("1").name == "Оригинал"
