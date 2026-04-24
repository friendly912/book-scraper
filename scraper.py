import requests
from bs4 import BeautifulSoup
import sqlite3
import time
import os

BASE_URL = "https://books.toscrape.com/"
CATALOGUE_URL = BASE_URL + "catalogue/"

# Rating conversion
rating_map = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5
}

# Create images folder
if not os.path.exists("images"):
    os.makedirs("images")

# Connect to SQLite database
conn = sqlite3.connect("books.db")
cursor = conn.cursor()

# Create table
cursor.execute("""
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT UNIQUE,
    price TEXT,
    rating INTEGER,
    link TEXT,
    image_file TEXT
)
""")

def download_image(img_url, title):
    try:
        img_data = requests.get(img_url).content
        filename = title.replace(" ", "_")[:50] + ".jpg"
        filepath = os.path.join("images", filename)

        with open(filepath, "wb") as f:
            f.write(img_data)

        return filename

    except:
        return None

page = 1

while True:

    url = CATALOGUE_URL + f"page-{page}.html"

    response = requests.get(url)

    if response.status_code != 200:
        print("No more pages found.")
        break

    soup = BeautifulSoup(response.text, "html.parser")

    books = soup.find_all("article", class_="product_pod")

    for book in books:

        # Title
        title = book.h3.a["title"]

        # Price
        price = book.find("p", class_="price_color").text

        # Rating
        rating_text = book.p["class"][1]
        rating_number = rating_map.get(rating_text, 0)

        # Link
        link = CATALOGUE_URL + book.h3.a["href"]

        # Image URL
        img_tag = book.find("img")
        img_url = BASE_URL + img_tag["src"].replace("../", "")

        # Download image
        image_file = download_image(img_url, title)

        try:
            cursor.execute("""
            INSERT INTO books (title, price, rating, link, image_file)
            VALUES (?, ?, ?, ?, ?)
            """, (title, price, rating_number, link, image_file))

            conn.commit()

        except sqlite3.IntegrityError:
            print("Duplicate skipped:", title)

    print(f"Page {page} scraped.")

    page += 1

    if page < 5:
        pass

    # Polite delay
    time.sleep(2)

conn.close()

print("Scraping completed successfully.")