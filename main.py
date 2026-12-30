from requests import RequestException

from models import (
    Book,
    InvalidPriceError,
    validate_price
)

from scraper import BookScraper

from storage import (
    load_books,
    save_books,
    ConsoleExporter,
    build_summary,
    export_report
)


def read_title(current=""):
    while True:
        title = input("Book title: ").strip() or current
        if title:
            return title
        print("Please enter a title.")


def read_price(current=None):
    while True:
        value = input("Price (LKR): ").strip()
        if not value and current is not None:
            return current
        try:
            return validate_price(value)
        except InvalidPriceError as error:
            print(error)


def read_availability(current=None):
    while True:
        choice = input("Availability (1. In stock, 2. Out of stock): ").strip()
        if not choice and current is not None:
            return current
        if choice == "1":
            return "In stock"
        if choice == "2":
            return "Out of stock"
        print("Please enter 1 or 2.")


def main():
    try:
        inventory = load_books()
    except RequestException:
        print("Connect to the internet to convert older prices to LKR. File unchanged.")
        return
    except (OSError, ValueError) as error:
        print(f"Cannot load data/books.json: {error}")
        print("Check the file and restart. No data was overwritten.")
        return

    while True:
        print("\n==============================")
        print("      BOOK PRICE TRACKER")
        print("==============================")
        print("1. View Books")
        print("2. Add Book")
        print("3. Search Book")
        print("4. Update Book")
        print("5. Delete Book")
        print("6. Scrape Books")
        print("7. View Summary")
        print("0. Save and Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            inventory.view_books()

        elif choice == "2":
            book = Book(read_title(), read_price(), read_availability())
            inventory.add_book(book)
            print(f"Book added successfully! ID: {book.id}")

        elif choice == "3":
            keyword = input("Enter all or part of the title: ").strip()
            if not keyword:
                print("Please enter a search term.")
                continue
            matches = inventory.search_books(keyword)
            if not matches:
                print("No matching books found.")
            for book in matches:
                print(book)

        elif choice in ("4", "5"):
            try:
                book_id = int(input("Enter book ID: "))
            except ValueError:
                print("Please enter a numeric ID.")
                continue

            book = inventory.find_by_id(book_id)
            if book is None:
                print("Book not found.")
                continue

            print(book)
            if choice == "4":
                print("Press Enter to keep the current value.")
                title = read_title(book.title)
                price = read_price(book.price)
                availability = read_availability(book.availability)
                inventory.update_book(book, title, price, availability)
                print("Book updated successfully!")
            else:
                confirm = input("Delete this book? (y/n): ").strip().lower()
                if confirm in ("y", "yes"):
                    inventory.delete_book(book)
                    print("Book deleted successfully!")
                else:
                    print("Delete cancelled.")

        elif choice == "6":
            print("Fetching pages 1 and 2 from Books to Scrape...")
            try:
                added, skipped = BookScraper().import_books(inventory)
                print(f"Added: {added} | Duplicate titles skipped: {skipped}")
            except RequestException as error:
                print(f"Download failed: {error}")
            except ValueError as error:
                print(f"Cannot read book data: {error}")

        elif choice == "7":
            try:
                summary = build_summary(inventory.books)

                exporter = ConsoleExporter(summary)

                exporter.export()

                answer = input(
                    "Save report as CSV? (y/n): "
                ).strip().lower()

                if answer == "y" or answer == "yes":
                    export_report(summary)

            except OSError as error:
                print(f"Could not save report: {error}")

            except (ValueError, ArithmeticError) as error:
                print(error)

        elif choice == "0":
            try:
                save_books(inventory)
            except (OSError, ValueError) as error:
                print(f"Save failed: {error}")
                print("Fix the problem and choose 0 again.")
                continue
            print("Books saved successfully!")
            print("Good Bye!")
            break

        else:
            print("Invalid Choice!")


if __name__ == "__main__":
    main()
