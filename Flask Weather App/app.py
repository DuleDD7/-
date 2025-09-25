import random
import requests
from statistics import mean
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy

# === КОНФИГ ===
API_KEY = "1681cc15a03361399099db4bfe786936"  # сложи си ключа тук
ROOT_URL = "https://api.openweathermap.org/data/2.5/weather"
CITY_POOL = [
    "Sofia","London","Tokyo","New York","Sydney","Paris","Berlin","Toronto","Dubai","Buenos Aires",
    "Nairobi","Reykjavik","Cairo","Rio de Janeiro","Seoul","Madrid","Lisbon","Chicago","Helsinki","Oslo",
    "Belgrade","Skopje","Bucharest","Istanbul","Athens","Warsaw","Prague","Vienna","Budapest","Zurich"
]

app = Flask(__name__)
app.secret_key = "dev"  # за flash съобщения; смени за прод

# SQLite база в локален файл
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///weather.sqlite3"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# === МОДЕЛ ===
class WeatherSample(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    city = db.Column(db.String(120), nullable=False, index=True)
    temp = db.Column(db.Float, nullable=False)
    humidity = db.Column(db.Integer, nullable=False)
    description = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

def fetch_city(city):
    params = {"q": city, "appid": API_KEY, "units": "metric", "lang": "bg"}
    r = requests.get(ROOT_URL, params=params, timeout=10)
    data = r.json()
    if str(data.get("cod")) != "200":
        raise RuntimeError(data.get("message", "Неуспешна заявка"))
    w = data.get("weather", [{}])[0]
    return {
        "city": data.get("name", city),
        "temp": data["main"]["temp"],
        "humidity": data["main"]["humidity"],
        "description": w.get("description", ""),
    }

@app.route("/", methods=["GET", "POST"])
def index():
    info = None
    error = None
    random_list = []
    stats = None
    last10 = None
    selected_city = None

    if request.method == "POST":
        # Търси конкретен град
        if "search" in request.form:
            selected_city = request.form.get("city", "").strip()
            try:
                info = fetch_city(selected_city)
            except Exception as e:
                error = str(e)

        # 5 произволни
        if "random5" in request.form:
            picked = random.sample(CITY_POOL, 5)
            data = []
            for c in picked:
                try:
                    data.append(fetch_city(c))
                except Exception as e:
                    data.append({"city": c, "description": f"грешка: {e}", "temp": None, "humidity": None})
            random_list = data
            valid = [d for d in data if isinstance(d.get("temp"), (int, float))]
            if valid:
                stats = {
                    "coldest": min(valid, key=lambda x: x["temp"]),
                    "avg": round(mean([x["temp"] for x in valid]), 1)
                }

        # REFRESH за конкретен град – записва в БД и презарежда
        if "refresh_city" in request.form:
            selected_city = request.form.get("refresh_city")
            try:
                d = fetch_city(selected_city)
                sample = WeatherSample(
                    city=d["city"],
                    temp=d["temp"],
                    humidity=d["humidity"],
                    description=d["description"],
                )
                db.session.add(sample)
                db.session.commit()
                flash(f"Записано ново измерване за {d['city']}.", "success")
                # след запис – показваме последните 10 за този град
                return redirect(url_for("history", city=d["city"]))
            except Exception as e:
                flash(str(e), "danger")

        # Покажи последните 10 за града (бутон „Последни 10“)
        if "last10_city" in request.form:
            selected_city = request.form.get("last10_city")
            return redirect(url_for("history", city=selected_city))

    return render_template("index.html",
                           info=info, error=error,
                           random_list=random_list, stats=stats,
                           last10=last10, selected_city=selected_city)

@app.route("/history/<city>")
def history(city):
    # Последните 10 записа за дадения град
    samples = (WeatherSample.query
               .filter_by(city=city)
               .order_by(WeatherSample.created_at.desc())
               .limit(10)
               .all())
    # обръщаме за по-лесно четене (най-стар → най-нов)
    samples = list(reversed(samples))
    # Ако има данни – бързи статистики:
    stats = None
    if samples:
        temps = [s.temp for s in samples]
        hums = [s.humidity for s in samples]
        stats = {
            "count": len(samples),
            "temp_avg": round(mean(temps), 1),
            "temp_min": min(temps),
            "temp_max": max(temps),
            "hum_avg": round(mean(hums), 1),
            "hum_min": min(hums),
            "hum_max": max(hums),
        }
    return render_template("history.html", city=city, samples=samples, stats=stats)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
