import json
from pathlib import Path

from flights_catalog.exceptions import BrokenFileError, UnsupportedFormatError
from flights_catalog.models import FlightRoute

FORMAT_VERSION = 1


def save_catalog(catalog, filename="catalog_data.json"):
    """Сохраняет все рейсы из каталога в файл"""

    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)

    data_to_save = {"format_version": FORMAT_VERSION, "routes": []}

    for route in catalog:
        data_to_save["routes"].append(
            {
                "id": route.id,
                "name": route.name,
                "category": route.category,
                "year": route.year,
                "plane_type": route.plane_type,
                "distance_km": route.distance_km,
            }
        )

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data_to_save, file, ensure_ascii=False, indent=4)


def load_catalog(catalog, filename="catalog_data.json"):
    """Загружает данные из файла, старые данные не пострадают при ошибках"""

    try:
        with open(filename, "r", encoding="utf-8") as file:
            data = json.load(file)
    except Exception:
        raise BrokenFileError("Файл сломан/пуст/не существует")

    if data.get("format_version") != FORMAT_VERSION:
        raise UnsupportedFormatError("Неподдерживаемый формат файла")

    temp_routes = []
    try:
        for item in data.get("routes", []):
            route = FlightRoute(
                id=item["id"],
                name=item["name"],
                category=item["category"],
                year=item["year"],
                plane_type=item["plane_type"],
                distance_km=item["distance_km"],
            )
            temp_routes.append(route)
    except Exception:
        raise BrokenFileError("Внутри файла не хватает данных для создания рейса")

    saved_path = catalog._autosave_path
    catalog._autosave_path = None

    try:
        catalog._data.clear()
        for route in temp_routes:
            catalog.add(route)
    finally:
        catalog._autosave_path = saved_path
