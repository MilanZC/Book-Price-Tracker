from math import isfinite


def format_price(value):
    return f"{value:.2f}"


class InvalidPriceError(ValueError):
    """Raised when a book price is invalid."""


def validate_price(value):
    message = "Enter a valid price of 0 or more."

    try:
        price = float(value)
    except (TypeError, ValueError, OverflowError):
        raise InvalidPriceError(message)

    if isinstance(value, bool):
        raise InvalidPriceError(message)

    if not isfinite(price):
        raise InvalidPriceError(message)

    if price < 0:
        raise InvalidPriceError(message)

    return price


class Book:
    def __init__(self, title, price, availability="In stock"):
        self.id = None
        self.title = title
        self.price = price
        self.availability = availability

    @property
    def title(self):
        return self._title

    @title.setter
    def title(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Please enter a title.")
        self._title = value.strip()

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        self._price = validate_price(value)

    def __str__(self):
        return (
            f"ID: {self.id}\n"
            f"Title: {self.title}\n"
            f"Price: LKR {format_price(self.price)}\n"
            f"Availability: {self.availability}\n"
            "--------------------"
        )


class Inventory:
    def __init__(self):
        self.books = []
        self.next_id = 1

    def __len__(self):
        return len(self.books)

    def add_book(self, book):
        book.id = self.next_id
        self.next_id += 1
        self.books.append(book)

    def view_books(self):
        if len(self) == 0:
            print("No books available!")
            return
        print(f"Total books: {len(self)}")
        for book in self.books:
            print(book)

    def search_books(self, keyword):
        matches = []
        keyword = keyword.lower()
        for book in self.books:
            if keyword in book.title.lower():
                matches.append(book)
        return matches

    def find_by_id(self, book_id):
        for book in self.books:
            if book.id == book_id:
                return book
        return None

    def update_book(self, book, title, price, availability):
        price = validate_price(price)
        book.title = title
        book.price = price
        book.availability = availability

    def delete_book(self, book):
        self.books.remove(book)
