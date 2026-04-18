"""
Web scraping sample: books.toscrape.com
Fetches book title, price, rating, and availability, then saves to CSV.

Usage:
    python scraper.py           # scrape real site
    python scraper.py --demo    # run with mock data (no network needed)
"""

import csv
import sys
import time
import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/catalogue/"
START_URL = "https://books.toscrape.com/catalogue/page-1.html"

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    )
}

MOCK_HTML = """
<html><body>
<ol class="row">
  <li><article class="product_pod">
    <h3><a title="A Light in the Attic" href="a-light-in-the-attic_1000/index.html">A Light in the Attic</a></h3>
    <p class="price_color">£51.77</p>
    <p class="star-rating Four"></p>
    <p class="availability">In stock</p>
  </article></li>
  <li><article class="product_pod">
    <h3><a title="Tipping the Velvet" href="tipping-the-velvet_999/index.html">Tipping the Velvet</a></h3>
    <p class="price_color">£53.74</p>
    <p class="star-rating One"></p>
    <p class="availability">In stock</p>
  </article></li>
  <li><article class="product_pod">
    <h3><a title="Soumission" href="soumission_998/index.html">Soumission</a></h3>
    <p class="price_color">£50.10</p>
    <p class="star-rating One"></p>
    <p class="availability">In stock</p>
  </article></li>
  <li><article class="product_pod">
    <h3><a title="Sharp Objects" href="sharp-objects_997/index.html">Sharp Objects</a></h3>
    <p class="price_color">£47.82</p>
    <p class="star-rating Four"></p>
    <p class="availability">In stock</p>
  </article></li>
  <li><article class="product_pod">
    <h3><a title="Sapiens: A Brief History of Humankind" href="sapiens_996/index.html">Sapiens: A Brief History of Humankind</a></h3>
    <p class="price_color">£54.23</p>
    <p class="star-rating Five"></p>
    <p class="availability">In stock</p>
  </article></li>
</ol>
</body></html>
"""


def parse_html(html: str) -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    books = []
    for article in soup.select("article.product_pod"):
        title = article.h3.a["title"]
        price = article.select_one("p.price_color").text.strip()
        rating_class = article.select_one("p.star-rating")["class"][1]
        rating = RATING_MAP.get(rating_class, 0)
        availability = article.select_one("p.availability").text.strip()
        books.append({
            "title": title,
            "price": price,
            "rating": rating,
            "availability": availability,
        })
    return books


def parse_page(url: str) -> tuple[list[dict], str | None]:
    response = requests.get(url, headers=HEADERS, timeout=10)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")

    books = parse_html(response.text)

    next_btn = soup.select_one("li.next > a")
    next_url = BASE_URL + next_btn["href"] if next_btn else None
    return books, next_url


def scrape(max_pages: int = 5, output_file: str = "books.csv") -> None:
    all_books: list[dict] = []
    url: str | None = START_URL
    page = 1

    while url and page <= max_pages:
        print(f"Fetching page {page}: {url}")
        books, url = parse_page(url)
        all_books.extend(books)
        page += 1
        if url:
            time.sleep(1)

    save_csv(all_books, output_file)


def scrape_demo(output_file: str = "books.csv") -> None:
    print("=== Demo mode (mock data) ===")
    books = parse_html(MOCK_HTML)
    print(f"Parsed {len(books)} books from mock HTML")
    save_csv(books, output_file)


def save_csv(books: list[dict], output_file: str) -> None:
    fieldnames = ["title", "price", "rating", "availability"]
    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(books)
    print(f"Saved {len(books)} books to {output_file}")
    for b in books:
        print(f"  [{b['rating']}★] {b['title']} - {b['price']}")


if __name__ == "__main__":
    demo_mode = "--demo" in sys.argv
    if demo_mode:
        scrape_demo(output_file="books.csv")
    else:
        scrape(max_pages=5, output_file="books.csv")
