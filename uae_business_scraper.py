import requests
import csv
import time
import os
import subprocess
import re
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ====== CONFIG ======
API_KEY = os.getenv('GOOGLE_API_KEY')  # Load API key from .env file
if not API_KEY:
    raise ValueError("GOOGLE_API_KEY not found in .env file")
    
RADIUS = 50000  # 50 km search

# ====== UAE CITIES ======
CITIES = {
    "Abu Dhabi": "24.4539,54.3773",
    "Dubai": "25.276987,55.296249",
    "Sharjah": "25.3463,55.4209",
    "Ajman": "25.4052,55.5136",
    "Umm Al Quwain": "25.5653,55.5533",
    "Ras Al Khaimah": "25.8007,55.9762",
    "Fujairah": "25.1288,56.3265",
    "Al Ain": "24.2075,55.7447"
}

# ====== PRESET CATEGORIES ======
CATEGORIES = [
    "cafeteria",
    "coffee shop",
    "bakery",
    "restaurant",
    "gym",
    "supermarket"
]

last_output_file = None  # To store last CSV path


# ====== HELPER FUNCTIONS ======
def extract_email_from_website(url):
    """Try to scrape first email found on the business website."""
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        resp = requests.get(url, headers=headers, timeout=5)
        if resp.status_code == 200:
            emails = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", resp.text)
            if emails:
                return emails[0]
    except:
        pass
    return "No email"


def get_nearby_places(api_key, location, radius, keyword):
    """Fetch all pages of Nearby Search results."""
    url = (
        f"https://maps.googleapis.com/maps/api/place/nearbysearch/json"
        f"?location={location}&radius={radius}&keyword={keyword}&key={api_key}"
    )
    all_results = []

    while True:
        resp = requests.get(url)
        data = resp.json()

        if data.get("status") not in ("OK", "ZERO_RESULTS"):
            break

        all_results.extend(data.get("results", []))

        next_token = data.get("next_page_token")
        if not next_token:
            break

        time.sleep(2)
        url = (
            f"https://maps.googleapis.com/maps/api/place/nearbysearch/json"
            f"?pagetoken={next_token}&key={api_key}"
        )

    return all_results


def get_place_details(api_key, place_id):
    """Fetch details for a place_id including phone number and email."""
    url = (
        f"https://maps.googleapis.com/maps/api/place/details/json"
        f"?place_id={place_id}&fields=name,formatted_phone_number,formatted_address,website"
        f"&key={api_key}"
    )
    resp = requests.get(url).json().get("result", {})
    phone = resp.get("formatted_phone_number", "No phone")
    if phone != "No phone" and not phone.startswith("+971"):
        phone = "+971 " + phone.lstrip("0")

    website = resp.get("website", None)
    email = extract_email_from_website(website) if website else "No email"

    return (
        resp.get("name", "N/A"),
        phone,
        resp.get("formatted_address", "No address"),
        email
    )


# ====== GUI ACTIONS ======
def start_scraper():
    global last_output_file
    
    # Reset GUI for fresh run
    status_label.config(text="")
    open_csv_button.pack_forget()
    progress_bar["value"] = 0
    root.update_idletasks()
    
    city_name = city_var.get()
    custom_cat = custom_category_var.get().strip()
    category = custom_cat if custom_cat else category_var.get()

    location = CITIES[city_name]
    date_str = datetime.now().strftime("%Y%m%d")
    output_file = f"{city_name.replace(' ', '_')}_{category.replace(' ', '_')}_{date_str}.csv"
    last_output_file = os.path.abspath(output_file)

    status_label.config(text=f"Searching for '{category}' in {city_name}...")
    root.update_idletasks()

    places = get_nearby_places(API_KEY, location, RADIUS, category)

    progress_bar["maximum"] = len(places)
    progress_bar["value"] = 0

    with open(output_file, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Name", "Phone Number", "Address", "Email"])

        for idx, place in enumerate(places, start=1):
            name, phone, address, email = get_place_details(API_KEY, place["place_id"])
            writer.writerow([name, phone, address, email])
            progress_bar["value"] = idx
            root.update_idletasks()

    status_label.config(text=f"✅ Done! Data saved to {output_file}")
    open_csv_button.pack(pady=5)
    messagebox.showinfo("Completed", f"Data saved to {output_file}")


def open_csv_file():
    if last_output_file and os.path.exists(last_output_file):
        try:
            if os.name == 'nt':
                os.startfile(last_output_file)
            else:
                subprocess.call(('open', last_output_file))
        except Exception as e:
            messagebox.showerror("Error", f"Could not open file: {e}")
    else:
        messagebox.showerror("Error", "No file found to open.")


# ====== GUI SETUP ======
root = tk.Tk()
root.title("UAE Business Scraper")
root.geometry("460x420")

tk.Label(root, text="Select UAE City/Emirate:").pack(pady=5)
city_var = tk.StringVar(value="Dubai")
city_dropdown = ttk.Combobox(root, textvariable=city_var, values=list(CITIES.keys()), state="readonly")
city_dropdown.pack()

tk.Label(root, text="Select business type/category from list:").pack(pady=5)
category_var = tk.StringVar(value=CATEGORIES[0])
category_dropdown = ttk.Combobox(root, textvariable=category_var, values=CATEGORIES, state="readonly")
category_dropdown.pack()

tk.Label(root, text="Or enter your own search category (overrides dropdown):").pack(pady=5)
custom_category_var = tk.StringVar()
custom_category_entry = tk.Entry(root, textvariable=custom_category_var, width=40)
custom_category_entry.pack()

start_button = tk.Button(root, text="Start Scraping", command=start_scraper)
start_button.pack(pady=10)

progress_bar = ttk.Progressbar(root, length=300, mode="determinate")
progress_bar.pack(pady=10)

status_label = tk.Label(root, text="")
status_label.pack()

open_csv_button = tk.Button(root, text="Open CSV File", command=open_csv_file)

root.mainloop()
