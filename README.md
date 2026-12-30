# Book Price Tracker

## About the Project

Book Price Tracker is a Python command-line application for managing book details and prices. Users can add their own books or get book details from the Books to Scrape website.

The program automatically converts website prices from British Pounds (GBP) to Sri Lankan Rupees (LKR) using an exchange rate API. Users can also view a price summary, export a CSV report and save their books for later use.

## Features

- Add, view, search, update and delete books.
- Scrape book titles, prices and availability from the first two pages of the website.
- Automatically convert scraped prices from GBP to LKR.
- Skip duplicate titles when importing books.
- Give each book a unique ID.
- Save and load book details using JSON.
- View the cheapest book, most expensive book and average price.
- Export a summary report as a CSV file.
- Handle invalid inputs, missing files and network errors.

## Technologies Used

| Technology | Purpose |
| --- | --- |
| Python | Build the application |
| Requests | Send requests to the website and API |
| BeautifulSoup | Read book details from the website |
| JSON | Save and load book details |
| CSV | Save the summary report |

## Project Structure

```text
Book-Price-Tracker/
├── main.py
├── models.py
├── scraper.py
├── storage.py
├── requirements.txt
└── README.md
```

| File | Description |
| --- | --- |
| `main.py` | Displays the menu and handles user inputs. |
| `models.py` | Contains the Book and Inventory classes and price validation. |
| `scraper.py` | Gets book details from the website and converts prices to LKR. |
| `storage.py` | Saves and loads data, calculates the summary and exports reports. |
| `requirements.txt` | Lists the required Python libraries. |
| `README.md` | Explains the project and how to run it. |

## Setup and Installation

1. Make sure Python 3 is installed on your computer.
2. Download and extract the ZIP file or clone the GitHub repository.
3. Open the project folder in VS Code or any other Python IDE.
4. Open a terminal in the project folder.
5. Install the required libraries using the following command:

```bash
python -m pip install -r requirements.txt
```

An internet connection is needed to install the libraries, scrape books and get the exchange rate.

## How to Run

Run the following command in the terminal:

```bash
python main.py
```

If your computer uses `python3` instead of `python`, use `python3` in both commands above.

## Main Menu

```text
==============================
      BOOK PRICE TRACKER
==============================
1. View Books
2. Add Book
3. Search Book
4. Update Book
5. Delete Book
6. Scrape Books
7. View Summary
0. Save and Exit
Enter your choice:
```

## Menu Options

| Option | Description |
| --- | --- |
| 1. View Books | View all saved books and their details. |
| 2. Add Book | Enter a title, price in LKR and availability. |
| 3. Search Book | Search using the full title or part of the title. |
| 4. Update Book | Update book details using the book ID. |
| 5. Delete Book | Delete a book using its ID after confirmation. |
| 6. Scrape Books | Get books from pages 1 and 2 and convert their prices to LKR. |
| 7. View Summary | View the price summary and save it as a CSV file if needed. |
| 0. Save and Exit | Save book details and close the program. |

## Sample Output

The following examples use sample books and prices.

### View Books

```text
Total books: 3
ID: 1
Title: Python Basics
Price: LKR 1500.00
Availability: In stock
--------------------
ID: 2
Title: Java Basics
Price: LKR 2500.00
Availability: In stock
--------------------
ID: 3
Title: HTML Basics
Price: LKR 1000.00
Availability: Out of stock
--------------------
```

### Price Summary

```text
BOOK PRICE SUMMARY
------------------
Total books: 3
Cheapest book: HTML Basics
Lowest price (LKR): 1000.00
Most expensive book: Java Basics
Highest price (LKR): 2500.00
Average price (LKR): 1666.67
Save report as CSV? (y/n):
```

Enter `y` to save the summary as a CSV file.

## Currency Conversion

When option 6 is selected, the program gets books from the first two pages of Books to Scrape. It gets the GBP to LKR exchange rate from the API and converts new book prices before adding them to the inventory.

Manually added books use LKR. Saved LKR prices do not change automatically when the exchange rate changes. Users can update them manually if needed.

## OOP Concepts Used

- **Classes and Objects:** The `Book` class represents a book. The `Inventory` class manages book objects.
- **Encapsulation:** The `Book` class uses `@property` to access and validate titles and prices.
- **Inheritance:** `CsvExporter` and `ConsoleExporter` inherit from the `Exporter` class.
- **Polymorphism:** Both child classes have their own `export()` method.
- **Magic Methods:** `__init__()` sets initial values, `__str__()` returns book details and `__len__()` returns the number of books.

## Saving Data and Reports

Book details are saved in `data/books.json` when option 0 is selected. The saved books are loaded when the program starts again. If the file does not exist, the program starts with an empty inventory.

The summary report is saved in `reports/report.csv`. The program creates the required folders and files when needed. A new CSV report replaces the previous report.

Always select **Save and Exit** before closing the program to save your changes.

## Error Handling

The program uses `try` and `except` to handle errors. It also uses a custom exception called `InvalidPriceError` to handle invalid prices.

For example:

```text
Price (LKR): -500
Enter a valid price of 0 or more.
```

The program also handles invalid book IDs, missing files and network errors. Website and API requests use a timeout and check the HTTP status code.

## Data Sources

- [Books to Scrape](https://books.toscrape.com/)
- [ExchangeRate-API](https://www.exchangerate-api.com/)
- API URL: https://open.er-api.com/v6/latest/GBP

Rates by [ExchangeRate-API](https://www.exchangerate-api.com/).

## About This Project

This project was created for the AIMP Smart Automation Tool capstone assignment at the Institute of Developers Stack.
