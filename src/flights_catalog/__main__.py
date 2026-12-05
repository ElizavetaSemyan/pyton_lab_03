from flights_catalog.catalog import Catalog
from flights_catalog.json_storage import load_catalog
from flights_catalog.models import FlightRoute


def main():

    catalog = Catalog(autosave_path="flights.json")

    route = FlightRoute(
        id="SU-100",
        name="Москва - Уфа",
        category="Внутренний",
        year=2026,
        plane_type="Airbus A320",
        distance_km=1200,
    )

    catalog.add(route)

    print(f"Сохранено рейсов, автоматически: {len(catalog)}")

    new_catalog = Catalog()
    load_catalog(new_catalog, "flights.json")
    print(f"Загружено рейсов: {len(new_catalog)}")


if __name__ == "__main__":
    main()
