from math import isfinite

import requests
from bs4 import BeautifulSoup

from models import Book, validate_price


class CurrencyConverter:
    def __init__(self):
        self.rate = None
        self.updated = None

    def fetch_rate(self):
        response = requests.get("https://open.er-api.com/v6/latest/GBP", timeout=10)
        if response.status_code != 200:
            raise requests.HTTPError(
                f"API request failed. Status code: {response.status_code}"
            )

        data = response.json()
        if not isinstance(data, dict) or data.get("result") != "success" or data.get("base_code") != "GBP":
            raise ValueError("Invalid exchange rate response.")

        rates = data.get("rates")
        rate = rates.get("LKR") if isinstance(rates, dict) else None
        if type(rate) not in (int, float) or not isfinite(rate) or rate <= 0:
            raise ValueError("Invalid LKR exchange rate.")
        self.rate = rate
        self.updated = data.get("time_last_update_utc", "Unknown")

    def to_lkr(self, price_gbp):
        if self.rate is None:
            raise ValueError("Fetch the exchange rate first.")
        price_lkr = price_gbp * self.rate
        return round(price_lkr, 2)


def convert_to_lkr(books):
    if len(books) == 0:
        return

    converter = CurrencyConverter()
    prices = []

    try:
        converter.fetch_rate()

        for book in books:
            price_lkr = converter.to_lkr(book.price)
            price_lkr = validate_price(price_lkr)
            prices.append(price_lkr)

    except (ArithmeticError, ValueError):
        raise ValueError("Cannot convert prices to LKR.")

    for i in range(len(books)):
        books[i].price = prices[i]

    print(
        "Rates by ExchangeRate-API "
        "(https://www.exchangerate-api.com)"
    )


class BookScraper:
    def scrape_page(self, page):
        url = f"https://books.toscrape.com/catalogue/page-{page}.html"
        response = requests.get(url, timeout=15)
        if response.status_code != 200:
            raise requests.HTTPError(
                f"Web scraping failed. Status code: {response.status_code}"
            )

        soup = BeautifulSoup(response.content, "html.parser", from_encoding="utf-8")
        cards = soup.select("article.product_pod")
        if not cards:
            raise ValueError(f"No books found on page {page}.")

        books = []
        for card in cards:
            link = card.select_one("h3 a[title]")
            price = card.select_one(".price_color")
            stock = card.select_one(".availability")
            if not link or not price or not stock:
                raise ValueError(f"Missing book details on page {page}.")

            amount = price.get_text(strip=True)
            availability = stock.get_text(strip=True)
            if not amount.startswith("£") or availability not in ("In stock", "Out of stock"):
                raise ValueError(f"Unexpected price or availability on page {page}.")
            books.append(Book(link["title"], amount[1:], availability))
        return books

    def import_books(self, inventory):
        # Fetch both pages before changing the inventory.
        books = self.scrape_page(1) + self.scrape_page(2)
        titles = set()
        for book in inventory.books:
            titles.add(book.title.lower())

        new_books = []
        for book in books:
            key = book.title.lower()
            if key not in titles:
                new_books.append(book)
                titles.add(key)
        convert_to_lkr(new_books)
        for book in new_books:
            inventory.add_book(book)
        added = len(new_books)
        skipped = len(books) - added
        return added, skipped
