# books_two/src/main.py
import duckdb
from bs4 import BeautifulSoup as bs
from playwright.sync_api import sync_playwright
import pandas as pd

with sync_playwright() as p:
    # 1. Launch a new browser instance (Firefox in this case).
    # `headless=False` makes the browser visible for debugging.
    browser = p.firefox.launch(headless=True, slow_mo=50)

    # 2. Open a new page within the browser.
    page = browser.new_page()

    # 3. Navigate to a URL.
    page.goto("https://books.toscrape.com")
    soup = bs(page.content(), "html.parser")

books = soup.find_all("article")
results = []
for book in books:
    result = {
        "title": book.find("img")["alt"],
        "price": float(book.find("p", class_="price_color").text[1:]),
    }
    results.append(result)

df = pd.DataFrame(results)
df.to_feather("results.feather")

conn = duckdb.connect()
q = """
    CREATE OR REPLACE TABLE books AS 
    SELECT * FROM df;
"""
conn.execute(q)

conn.close()
# test the table
df2 = conn.sql("SELECT * FROM books;").df()
print(df2.head())
