import json
import csv
import sqlite3
from pathlib import Path

def export_to_csv(menu_by_date, filename="data/menus.csv"):
    Path("data").mkdir(parents=True, exist_ok=True)
    with open(filename, "w", newline='', encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Date", "Location", "Meal", "Station", "Food Item"])
        for date, locations in menu_by_date.items():
            for location, meals in locations.items():
                if "info" in meals:
                    writer.writerow([date, location, "N/A", "N/A", meals["info"]])
                    continue
                for meal, stations in meals.items():
                    for station, items in stations.items():
                        for item in items:
                            writer.writerow([date, location, meal, station, item])

def export_to_json(menu_by_date, filename="data/menus.json"):
    Path("data").mkdir(parents=True, exist_ok=True)
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(menu_by_date, f, indent=2)

def export_to_sqlite(menu_by_date, db_path="data/menus.db"):
    Path("data").mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS menu (
            date TEXT,
            location TEXT,
            meal TEXT,
            station TEXT,
            food_item TEXT
        )
    ''')
    c.execute('DELETE FROM menu')
    for date, locations in menu_by_date.items():
        for location, meals in locations.items():
            if "info" in meals:
                c.execute('INSERT INTO menu VALUES (?, ?, ?, ?, ?)',
                          (date, location, "N/A", "N/A", meals["info"]))
                continue
            for meal, stations in meals.items():
                for station, items in stations.items():
                    for item in items:
                        c.execute('INSERT INTO menu VALUES (?, ?, ?, ?, ?)',
                                  (date, location, meal, station, item))
    conn.commit()
    conn.close()

def queue_alerts(alerts, path="data/alerts.json"):
    from pathlib import Path
    import json

    Path("data").mkdir(exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(alerts, f, indent=2)


def queue_alerts_by_user(alerts_by_user, path="data/alerts_by_user.json"):

    Path("data").mkdir(parents=True, exist_ok=True)

    cleaned = {str(uid): msgs for uid, msgs in alerts_by_user.items() if msgs}

    with open(path, "w", encoding="utf-8") as f:
        json.dump(cleaned, f, indent=2, ensure_ascii=False)