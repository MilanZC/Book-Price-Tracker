import csv
import json
from math import isfinite
from pathlib import Path

from models import Book, Inventory, format_price
from scraper import convert_to_lkr


DATA_FILE = Path(__file__).parent / "data" / "books.json"
REPORT_DIR = Path(__file__).parent / "reports"


def save_books(inventory):
    books = []
    for book in inventory.books:
        books.append({
            "id": book.id,
            "title": book.title,
            "price": book.price,
            "availability": book.availability,
        })

    data = {"currency": "LKR", "next_id": inventory.next_id, "books": books}
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    # Replace the previous save only after writing the entire file.
    temporary = DATA_FILE.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4, allow_nan=False)
    temporary.replace(DATA_FILE)


def load_books():
    inventory = Inventory()
    try:
        with DATA_FILE.open(encoding="utf-8-sig") as file:
            data = json.load(file)
    except FileNotFoundError:
        return inventory

    if not isinstance(data, dict) or not isinstance(data.get("books"), list):
        raise ValueError("Invalid inventory format.")
    next_id = data.get("next_id")
    if type(next_id) is not int or next_id < 1:
        raise ValueError("Invalid next ID.")

    seen_ids = set()
    for item in data["books"]:
        if not isinstance(item, dict):
            raise ValueError("Invalid book record.")
        book_id = item.get("id")
        if type(book_id) is not int or not 0 < book_id < next_id or book_id in seen_ids:
            raise ValueError("Invalid or duplicate book ID.")
        availability = item.get("availability")
        if availability not in ("In stock", "Out of stock"):
            raise ValueError("Invalid availability.")

        book = Book(item.get("title"), item.get("price"), availability)
        book.id = book_id
        inventory.books.append(book)
        seen_ids.add(book_id)

    # Earlier versions saved all prices in GBP without a currency field.
    currency = data.get("currency", "GBP")
    if currency == "GBP":
        convert_to_lkr(inventory.books)
    elif currency != "LKR":
        raise ValueError("Unsupported inventory currency.")
    inventory.next_id = next_id
    return inventory


def build_summary(books):
    if len(books) == 0:
        raise ValueError("Add or scrape books first.")

    prices = []

    for book in books:
        prices.append(book.price)

    lowest_price = min(prices)
    highest_price = max(prices)

    average_price = sum(prices) / len(prices)
    if not isfinite(average_price):
        raise ValueError("Prices are too large to calculate the average.")

    cheapest = None
    most_expensive = None

    for book in books:
        if cheapest is None and book.price == lowest_price:
            cheapest = book

        if most_expensive is None and book.price == highest_price:
            most_expensive = book

    return {
        "Total books": len(books),
        "Cheapest book": cheapest.title,
        "Lowest price (LKR)": format_price(lowest_price),
        "Most expensive book": most_expensive.title,
        "Highest price (LKR)": format_price(highest_price),
        "Average price (LKR)": format_price(average_price)
    }


def format_summary(summary):
    lines = [
        "BOOK PRICE SUMMARY",
        "------------------"
    ]

    for label, value in summary.items():
        lines.append(f"{label}: {value}")

    return "\n".join(lines)


class Exporter:
    def __init__(self, summary):
        self.summary = summary

    def export(self):
        raise NotImplementedError


class CsvExporter(Exporter):
    filename = "report.csv"

    def export(self):
        REPORT_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        path = REPORT_DIR / self.filename

        temporary = path.with_suffix(".csv.tmp")

        with open(
            temporary,
            "w",
            encoding="utf-8",
            newline=""
        ) as file:

            writer = csv.writer(file)

            writer.writerow(["Metric", "Value"])

            for label, value in self.summary.items():

                if isinstance(value, str):
                    if value.startswith(("=", "+", "-", "@")):
                        value = "'" + value

                writer.writerow([label, value])

        temporary.replace(path)

        return path


class ConsoleExporter(Exporter):
    def export(self):
        print(format_summary(self.summary))


def export_report(summary):
    exporter = CsvExporter(summary)

    path = exporter.export()

    print(f"Report saved to {path}")
