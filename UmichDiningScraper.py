import requests
import csv
import json
import sqlite3
from pathlib import Path
from bs4 import BeautifulSoup

class UmichDiningScraper:
    BASE_URL = "https://dining.umich.edu/menus-locations/dining-halls/"

    def __init__(self, location="east-quad", date=None):
        self.location = location.strip().lower()
        self.date = date  
        self.soup = None
        self.meals = {}

    def fetch(self):
        url = f"{self.BASE_URL}{self.location}/?menuDate={self.date}"
        response = requests.get(url)
        if not response.ok:
            raise Exception(f"Failed to fetch menu for {self.location} on {self.date}")
        self.soup = BeautifulSoup(response.text, "lxml")

    def parse(self):
        if self.soup is None:
            raise Exception("HTML content not loaded. Run fetch() first.")
        
        no_menu_msg = self.soup.find("p", class_="no-menu")
        if no_menu_msg:
            self.meals = {"info": "No menu available"}
            return
        
        for h3 in self.soup.find_all("h3"):
            meal_name = h3.get_text(strip=True)
            courses_div = h3.find_next_sibling("div", class_="courses")
            if not courses_div:
                continue

            self.meals[meal_name] = {}

            for station_li in courses_div.select("ul.courses_wrapper > li"):
                h4 = station_li.find("h4")
                if not h4:
                    continue
                station_name = h4.get_text(strip=True)
                self.meals[meal_name][station_name] = []

                for item_div in station_li.select("ul.items div.item-name"):
                    food = item_div.get_text(strip=True)
                    self.meals[meal_name][station_name].append(food)
    
    def scrape_menu(self):
        self.fetch()
        self.parse()
        return self.meals

    def print_menu(self):
        for meal, stations in self.meals.items():
            print(f"\n=== {meal} ===")
            for station, foods in stations.items():
                print(f"\n  {station}:")
                for food in foods:
                    print(f"    - {food}")
