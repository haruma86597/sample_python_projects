import httpx
from bs4 import BeautifulSoup

request = httpx.get(
    "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"
)
soup = BeautifulSoup(request.content, "lxml")
tmp = soup.find_all("div", class_="product_main")

name_el = soup.find("div", class_="product_main").find("h1")
name = name_el.text

table = soup.find_all("table")
print(len(table))

breadcrumb_el = soup.find("ul", class_="breadcrumb")
child_els = breadcrumb_el.find_all("a")
child_text = []
for child in child_els:
    child_text.append(child.text)
print(child_text)
