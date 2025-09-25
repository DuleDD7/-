import random
import requests
from statistics import mean
from django.shortcuts import render, redirect
from .models import WeatherSample

API_KEY = "1681cc15a03361399099db4bfe786936"  # сложи си твоя API ключ
ROOT_URL = "https://api.openweathermap.org/data/2.5/weather"

CITY_POOL = [
    "Sofia","London","Tokyo","New York","Sydney","Paris","Berlin","Toronto","Dubai","Buenos Aires",
    "Nairobi","Reykjavik","Cairo","Rio de Janeiro","Seoul","Madrid","Lisbon","Chicago","Helsinki","Oslo",
    "Belgrade","Skopje","Bucharest","Istanbul","Athens","Warsaw","Prague","Vienna","Budapest","Zurich"
]

def fetch_city(city):
    params = {"q": city, "appid": API_KEY, "units": "metric", "lang": "bg"}
    r = requests.get(ROOT_URL, params=params, timeout=10)
    data = r.json()
    if str(data.get("cod")) != "200":
        raise RuntimeError(data.get("message", "Неуспешна заявка"))
    weather = data.get("weather", [{}])[0]
    return {
        "city": data.get("name", city),
        "temp": data["main"]["temp"],
        "humidity": data["main"]["humidity"],
        "description": weather.get("description", ""),
    }

def index(request):
    info = None
    error = None
    random_list = []
    stats = None

    if request.method == "POST":
        if "search" in request.POST:
            city = request.POST.get("city", "").strip()
            try:
                info = fetch_city(city)
            except Exception as e:
                error = str(e)

        if "random5" in request.POST:
            picked = random.sample(CITY_POOL, 5)
            data = []
            for c in picked:
                try:
                    data.append(fetch_city(c))
                except Exception as e:
                    data.append({"city": c, "description": f"грешка: {e}", "temp": None, "humidity": None})
            random_list = data
            valid = [d for d in data if isinstance(d.get("temp"), (int,float))]
            if valid:
                stats = {
                    "coldest": min(valid, key=lambda x: x["temp"]),
                    "avg": round(mean([x["temp"] for x in valid]), 1)
                }

    return render(request, "index.html", {
        "info": info,
        "error": error,
        "random_list": random_list,
        "stats": stats,
    })

def refresh_city(request, city):
    try:
        d = fetch_city(city)
        WeatherSample.objects.create(
            city=d["city"],
            temp=d["temp"],
            humidity=d["humidity"],
            description=d["description"]
        )
        return redirect("history", city=d["city"])
    except Exception as e:
        return render(request, "index.html", {"error": str(e)})

def history(request, city):
    samples = WeatherSample.objects.filter(city=city).order_by("-created_at")[:10]
    samples = list(reversed(samples))  # за по-удобно четене
    stats = None
    if samples:
        temps = [s.temp for s in samples if s.temp is not None]
        hums = [s.humidity for s in samples if s.humidity is not None]
        if temps and hums:  # проверка да не делим на 0
            stats = {
                "count": len(temps),
                "temp_avg": round(sum(temps) / len(temps), 1),
                "temp_min": min(temps),
                "temp_max": max(temps),
                "hum_avg": round(sum(hums) / len(hums), 1),
                "hum_min": min(hums),
                "hum_max": max(hums),
            }
    return render(request, "history.html", {"city": city, "samples": samples, "stats": stats})
