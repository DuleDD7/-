import os
import random
import tkinter as tk
from tkinter import ttk, messagebox
import requests
from statistics import mean

API_KEY = "1681cc15a03361399099db4bfe786936"  # остави тук своя ключ
ROOT_URL = "https://api.openweathermap.org/data/2.5/weather"

CITY_POOL = [
    "Sofia","London","Tokyo","New York","Sydney","Paris","Berlin","Toronto","Dubai","Buenos Aires",
    "Nairobi","Reykjavik","Cairo","Rio de Janeiro","Seoul","Madrid","Lisbon","Chicago","Helsinki","Oslo",
    "Belgrade","Skopje","Bucharest","Istanbul","Athens","Warsaw","Prague","Vienna","Budapest","Zurich"
]

def fetch_city(city):
    if not API_KEY:
        raise RuntimeError("Липсва API ключ.")
    params = {"q": city, "appid": API_KEY, "units": "metric", "lang": "bg"}
    r = requests.get(ROOT_URL, params=params, timeout=10)
    data = r.json()
    if str(data.get("cod")) != "200":
        raise RuntimeError(data.get("message", "Неуспешна заявка"))

    weather = data.get("weather", [{}])[0]
    desc = weather.get("description", "").lower()
    main = weather.get("main", "").lower()
    cloudy = ("cloud" in main) or ("cloud" in desc) or ("дъж" in desc) or ("сняг" in desc)
    sunny = ("clear" in main) or ("ясно" in desc)

    return {
        "city": data.get("name", city),
        "temp": data["main"]["temp"],
        "humidity": data["main"]["humidity"],
        "description": desc,
        "cloudy": cloudy,
        "sunny": sunny,
    }

def format_info(d):
    sky = "слънчево" if d["sunny"] else ("облачно/вали" if d["cloudy"] else "смесено")
    return f"{d['city']}: {d['description']} | {sky} | t={d['temp']}°C | влажност={d['humidity']}%"

# === Tkinter GUI ===
class WeatherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Weather App (Tkinter)")
        self.geometry("600x400")

        self.city_var = tk.StringVar()
        ttk.Label(self, text="Въведете град:").pack(pady=5)
        ttk.Entry(self, textvariable=self.city_var).pack(fill="x", padx=10)

        btns = ttk.Frame(self); btns.pack(pady=5)
        ttk.Button(btns, text="Търси", command=self.search_city).pack(side="left", padx=5)
        ttk.Button(btns, text="5 Random", command=self.show_random).pack(side="left", padx=5)

        self.output = tk.Text(self, height=15)
        self.output.pack(fill="both", expand=True, padx=10, pady=10)

    def log(self, text):
        self.output.insert("end", text + "\n")
        self.output.see("end")

    def search_city(self):
        city = self.city_var.get().strip()
        if not city:
            return
        try:
            d = fetch_city(city)
            self.log(format_info(d))
        except Exception as e:
            messagebox.showerror("Грешка", str(e))

    def show_random(self):
        self.output.delete("1.0", "end")
        picked = random.sample(CITY_POOL, 5)
        data = []
        for c in picked:
            try:
                d = fetch_city(c)
                data.append(d)
                self.log(format_info(d))
            except Exception as e:
                self.log(f"! {c}: грешка → {e}")
        if data:
            coldest = min(data, key=lambda x: x["temp"])
            avg_t = mean([x["temp"] for x in data])
            self.log(f"\nНай-студен: {coldest['city']} ({coldest['temp']}°C)")
            self.log(f"Средна температура: {avg_t:.1f}°C")

if __name__ == "__main__":
    WeatherApp().mainloop()
