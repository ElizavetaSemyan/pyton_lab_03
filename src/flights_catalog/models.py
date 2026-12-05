from dataclasses import dataclass

from flights_catalog.exceptions import InvalidDataError


@dataclass
class FlightRoute:
    id: str
    name: str
    category: str
    year: int
    plane_type: str
    distance_km: int

    def __post_init__(self) -> None:
        """Проверка данных сразу при создании рейса"""
        if not self.id or not self.id.strip():
            raise InvalidDataError("ID рейса не может быть пустым")

        if not self.name or not self.name.strip():
            raise InvalidDataError("У маршрута должно быть название")

        if not self.category or not self.category.strip():
            raise InvalidDataError("Категория рейса не может быть пустой")

        if self.year < 1980 or self.year > 2030:
            raise InvalidDataError("Указан нереалистичный год рейса")

        if self.distance_km <= 0:
            raise InvalidDataError("Дистанция полета должна быть больше нуля")
