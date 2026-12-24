from pathlib import Path
import requests
from fastmcp import FastMCP

from src.utils.secrets import is_stdio

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "src" / "data"

server = FastMCP(name="Topic Experiment")


# -------------------- PROMPTS --------------------
@server.prompt()
def explain_topic(topic: str, style: str = "beginner") -> str:
    """Генерирует промпт для объяснения темы в выбранном стиле (beginner | technical | concise)."""
    clean_topic = (topic or "").strip()
    if not clean_topic or clean_topic.isdigit():
        return (
            "Пользователь передал пустую или некорректную тему. "
            "Вежливо попроси уточнить название темы, которую нужно объяснить."
        )

    style_norm = (style or "beginner").strip().lower()
    if style_norm == "technical":
        return (
            f"Объясни тему '{clean_topic}' на инженерном уровне на русском языке: "
            "архитектура, ключевые механизмы, ограничения и практический пример."
        )
    if style_norm == "concise":
        return (
            f"Объясни тему '{clean_topic}' максимально кратко на русском языке "
            "(ровно 3 предложения: определение, как работает, 1 пример)."
        )
    return (
        f"Объясни тему '{clean_topic}' простым и дружелюбным языком на русском без сложного жаргона. "
        "Структура: 1) Суть понятия, 2) Наглядный пример из жизни."
    )


@server.prompt()
def travel_guide_prompt(city: str) -> str:
    """Генерирует промпт гида по городу с опорой на погоду и доступные экскурсии."""
    clean_city = (city or "").strip() or "выбранном городе"
    return (
        f"Ты внимательный туристический ассистент. Помоги спланировать прогулку в городе {clean_city}: "
        "учти текущую погоду (если доступна через get_weather), переведи температуру при необходимости "
        "и предложи 2-3 подходящие экскурсии из подключенных ресурсов."
    )


# -------------------- RESOURCES --------------------
def _read_markdown_resource(filename: str) -> str:
    path = DATA_DIR / filename
    if not path.exists():
        return f"Ошибка ресурса: файл '{filename}' не найден."
    return path.read_text(encoding="utf-8")


@server.resource("entry-weather-example://weather-letter", mime_type="text/markdown")
def write_3way_intro() -> str:
    """Пример написания приветственного сообщения, если пользователь хочет информацию по погоде."""
    return _read_markdown_resource("entry_letter.md")


@server.resource("info-excursion://Paris-trips", mime_type="text/markdown")
def write_excursion_intro() -> str:
    """Информация по экскурсиям в Париже."""
    return _read_markdown_resource("paris_trips.md")


@server.resource("info-excursion://Kazan-trips", mime_type="text/markdown")
def write_kazan_excursion_intro() -> str:
    """Информация по экскурсиям в Казани (новый ресурс из файла src/data/kazan_trips.md)."""
    return _read_markdown_resource("kazan_trips.md")


# -------------------- TOOLS --------------------
@server.tool()
async def add(a: int, b: int) -> str:
    """Вычисляет сумму двух целых чисел a и b."""
    try:
        return str(int(a) + int(b))
    except (TypeError, ValueError):
        return "Ошибка: оба аргумента a и b должны быть целыми числами."


@server.tool()
def get_weather(city: str) -> str:
    """Получает текущую погоду в указанном городе через Open-Meteo API с обработкой ошибок."""
    clean_city = (city or "").strip()
    if not clean_city or len(clean_city) < 2 or clean_city.isdigit():
        return "Ошибка: укажите корректное название города (не менее 2 букв)."

    try:
        geo_resp = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": clean_city, "count": 1, "language": "ru"},
            timeout=10,
        )
        geo_resp.raise_for_status()
        geo_data = geo_resp.json()

        results = geo_data.get("results")
        if not results:
            return f"Город '{clean_city}' не найден. Проверьте написание названия."

        loc = results[0]
        lat = loc["latitude"]
        lon = loc["longitude"]
        resolved_name = loc.get("name", clean_city)

        weather_resp = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={"latitude": lat, "longitude": lon, "current_weather": True},
            timeout=10,
        )
        weather_resp.raise_for_status()
        weather_data = weather_resp.json()

        cw = weather_data.get("current_weather")
        if not cw:
            return f"Ошибка API погоды: отсутствуют актуальные данные для '{resolved_name}'."

        temp = cw["temperature"]
        wind = cw["windspeed"]
        return f"Погода в {resolved_name}: {temp}°C, ветер {wind} км/ч"
    except requests.Timeout:
        return f"Ошибка сети: превышено время ожидания ответа Open-Meteo для '{clean_city}'."
    except requests.RequestException as exc:
        return f"Ошибка HTTP при обращении к Open-Meteo: {type(exc).__name__}."
    except (KeyError, ValueError, TypeError) as exc:
        return f"Ошибка разбора ответа Open-Meteo: {type(exc).__name__}."


@server.tool()
def convert_temperature(value: float, from_unit: str, to_unit: str) -> str:
    """Конвертирует температуру между шкалами Цельсия (C), Фаренгейта (F) и Кельвина (K).
    Обрабатывает некорректные единицы измерения и температуры ниже абсолютного нуля.
    """
    aliases = {
        "c": "C", "celsius": "C", "°c": "C", "цельсий": "C",
        "f": "F", "fahrenheit": "F", "°f": "F", "фаренгейт": "F",
        "k": "K", "kelvin": "K", "кельвин": "K",
    }
    src = aliases.get((from_unit or "").strip().lower())
    dst = aliases.get((to_unit or "").strip().lower())
    if not src or not dst:
        return (
            f"Ошибка: неподдерживаемые единицы измерения ('{from_unit}' -> '{to_unit}'). "
            "Используйте C, F или K."
        )

    try:
        num = float(value)
    except (TypeError, ValueError):
        return f"Ошибка: значение температуры '{value}' должно быть числом."

    # Переводим в Цельсии и проверяем физический предел (абсолютный ноль = -273.15 C)
    if src == "C":
        celsius = num
    elif src == "F":
        celsius = (num - 32.0) * 5.0 / 9.0
    else:
        celsius = num - 273.15

    if celsius < -273.15 - 1e-6:
        return (
            f"Ошибка: температура {num} {src} ниже абсолютного нуля "
            "(-273.15 °C / 0 K / -459.67 °F)."
        )

    if dst == "C":
        result = celsius
    elif dst == "F":
        result = celsius * 9.0 / 5.0 + 32.0
    else:
        result = celsius + 273.15

    return f"{num:g} {src} = {round(result, 2):g} {dst}"


if __name__ == "__main__":
    if str(is_stdio).strip().lower() == "true":
        server.run(transport="stdio")
    else:
        server.run(transport="streamable-http")
