# main.py
from UmichDiningScraper import UmichDiningScraper
from datetime import date, timedelta
import export_functions as ex
import logging
import subprocess
import os
import json
from pathlib import Path

def get_week_dates(start_day=0):
    today = date.today()
    start = today - timedelta(days=(today.weekday() - start_day))
    return [(start + timedelta(days=i)).isoformat() for i in range(7)]

def check_keywords(menu, date_str, location, keywords):
    hits = []
    if not menu or not isinstance(menu, dict):
        return hits
    for meal, stations in menu.items():
        if isinstance(stations, dict):
            for station, items in stations.items():
                for item in items:
                    low = item.lower()
                    if any(kw in low for kw in keywords):
                        hits.append(f"{item} at {location} on {date_str}")
    return hits

def load_user_prefs(path="data/user_alerts.json"):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)  
    except FileNotFoundError:
        return {}

def main():
    Path("logging").mkdir(exist_ok=True)
    logging.basicConfig(filename="logging/scrape.log", level=logging.INFO)
    logging.info("Starting weekly menu scrape")

    menus_by_date = {}
    dates = get_week_dates()

    DINING_LOCATIONS = [
        'bursley', 'east-quad', 'markley',
        'mosher-jordan', 'north-quad', 'south-quad', 'twigs-at-oxford'
    ]

    user_prefs = load_user_prefs()
    user_hits = {uid: [] for uid in user_prefs.keys()}

    for date_str in dates:
        menus_by_date.setdefault(date_str, {})

        for location in DINING_LOCATIONS:
            try:
                scraper = UmichDiningScraper(location=location, date=date_str)
                menu = scraper.scrape_menu()
                menus_by_date[date_str][location] = menu
                logging.info(f"Scraped {location} on {date_str}")

                for uid, pref in user_prefs.items():
                    kws = [k.lower() for k in pref.get("keywords", [])]
                    if not kws:
                        continue
                    user_hits[uid].extend(check_keywords(menu=menu, date_str=date_str, location=location, keywords=kws))

            except Exception as e:
                logging.warning(f"Failed {location} on {date_str}: {e}")
                menus_by_date[date_str][location] = {}

    week_start = dates[0]
    ex.export_to_json(menus_by_date, f"data/weekly_{week_start}.json")
    ex.export_to_csv(menus_by_date, f"data/weekly_{week_start}.csv")
    ex.export_to_sqlite(menus_by_date, f"data/weekly_{week_start}.db")

    alerts_by_user = {uid: hits for uid, hits in user_hits.items() if hits}
    if alerts_by_user:
        logging.info(f"ALERTS FOUND for users: {[uid for uid in alerts_by_user]}")
        ex.queue_alerts_by_user(alerts_by_user)

        env = os.environ.copy()
        env["SEND_MODE"] = "1"
        try:
            subprocess.run(["python3", "dm_bot.py"], check=True, env=env)
            logging.info("DM dispatch executed successfully")
        except subprocess.CalledProcessError as e:
            logging.error(f"DM dispatch failed: {e}")
            error_occured = True

    logging.info(f"Completed weekly export for {week_start}")

if __name__ == "__main__":
    main()
