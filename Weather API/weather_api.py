import os
import random
import requests
from statistics import mean

api_key = "1681cc15a03361399099db4bfe786936"  # оставете си своя ключ

root_url = "https://api.openweathermap.org/data/2.5/weather?"

CITY_POOL = [
    "Sofia","London","Tokyo","New York","Sydney","Paris","Berlin","Toronto","Dubai","Buenos Aires",
    "Nairobi","Reykjavik","Cairo","Rio de Janeiro","Seoul","Madrid","Lisbon","Chicago","Helsinki","Oslo",
    "Belgrade","Skopje","Bucharest","Istanbul","Athens","Warsaw","Prague","Vienna","Budapest","Zurich"
]

def fetch_city(city_name: str):
    if not api_key:
        raise RuntimeError("Липсва API ключ. Сложи го в променливата api_key или през OPENWEATHER_API_KEY.")

    # lang=bg за български описания; units=metric за °C
    url = f"{root_url}q={city_name}&appid={api_key}&units=metric&lang=bg"
    r = requests.get(url, timeout=10)
    data = r.json()

    # OpenWeather връща 'cod'
    if str(data.get('cod')) != '200':
        raise RuntimeError(data.get('message', 'Неуспешна заявка'))

    weather_list = data.get("weather") or [{}]
    weather_main = (weather_list[0].get("main") or "").lower()
    weather_desc = (weather_list[0].get("description") or "").lower()

    is_cloudy_or_rainy = ("cloud" in weather_main) or ("cloud" in weather_desc) \
                         or ("rain" in weather_main) or ("дъж" in weather_desc) \
                         or ("snow" in weather_main) or ("сняг" in weather_desc)
    is_sunny = ("clear" in weather_main) or ("ясно" in weather_desc)

    return {
        "city": data.get("name", city_name),
        "temp": data["main"]["temp"],
        "humidity": data["main"]["humidity"],
        "description": weather_desc,  # на български, заради lang=bg
        "cloudy": is_cloudy_or_rainy,
        "sunny": is_sunny,
    }

def print_city_info(d):
    sky = "слънчево" if d["sunny"] else ("облачно/вали" if d["cloudy"] else "смесено")
    print(f"- {d['city']}: {d['description']} | небе: {sky} | t={d['temp']}°C | влажност={d['humidity']}%")

def main():
    print("=== 5 произволно града ===")
    picked = random.sample(CITY_POOL, 5)
    results = []

    for c in picked:
        try:
            d = fetch_city(c)
            results.append(d)
            print_city_info(d)
        except Exception as e:
            print(f"! {c}: грешка → {e}")

    valid = [d for d in results if isinstance(d.get("temp"), (int, float))]
    if valid:
        coldest = min(valid, key=lambda x: x["temp"])
        avg_t = mean([x["temp"] for x in valid])
        print(f"\nНай-студен град: {coldest['city']} ({coldest['temp']}°C)")
        print(f"Средна температура (от 5-те града): {avg_t:.1f}°C")
    else:
        print("\nНяма валидни данни за изчисляване на статистики.")

    while True:
        q = input("\nВъведете град (или 'q' за край): ").strip()
        if q.lower() in ("q", "quit", "exit"):
            break
        if not q:
            continue
        try:
            d = fetch_city(q)
            print_city_info(d)
        except Exception as e:
            print(f"! Грешка: {e}")

if __name__ == "__main__":
    main()
