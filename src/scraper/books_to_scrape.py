import decimal
from decimal import Decimal

import data_model
import httpx
from bs4 import BeautifulSoup


class BookstoScrape:
    root_url = "https://books.toscrape.com/"

    def __init__(self):
        self.products: list[Product] = []

    def get_products_urls() -> list[str]:
        request = httpx.get(BookstoScrape.root_url)
        soup = BeautifulSoup(request.content, "lxml")
        products_el = soup.find_all("article", class_="product_pod")
        products_urls = []
        for product in products_el:
            products_urls.append(product.find("a", href=True).get("href"))
        return products_urls

    def union_url(url: str) -> str:
        return BookstoScrape.root_url + url

    def add_product(self, product):
        self.products.append(product)


class Product:
    none_soup_message = "soupがありません"
    fail_find_message = "有効なジャンルが見つかりませんでした。"

    def __init__(self, url: str):
        self.url: str = url
        self.name: str | None = None
        self.price: Decimal | None = None
        self.available: bool | None = None
        self.description: str | None = None
        self.genre: data_model.Genre | None = None

        self.soup: BeautifulSoup | None = None  # 再取得のコストが重いのでここに書く

    def get_soup(self):
        if self.soup is None:
            request = httpx.get(self.url)
            self.soup = BeautifulSoup(request.content, "lxml")
            return self.soup
        else:
            return self.soup

    def get_name(self) -> str:
        if self.soup is None:
            raise ValueError(Product.none_soup_message)
        else:
            name_el = self.soup.find("div", class_="product_main").find("h1")
            self.name = name_el.text
            return self.name

    def get_price(self) -> Decimal:
        if self.soup is None:
            raise ValueError(Product.none_soup_message)
        else:
            table = self.soup.find("table")
            th = table.find("th", string="Price (incl. tax)")
            td = th.find_next_sibling("td")
            price_txet = td.text
            self.price = decimal(price_txet.strip().lstrip("£$¥€").replace(",", ""))
            return self.price

    def get_available(self) -> bool:
        if self.soup is None:
            raise ValueError(Product.none_soup_message)
        else:
            table = self.soup.find("table")
            th = table.find("th", string="Availability")
            td = th.find_next_sibling("td")
            if "In stock" in td.text:
                self.available = True
            else:
                self.available = False
            return self.available

    def get_description(self) -> str:
        if self.soup is None:
            raise ValueError(Product.none_soup_message)
        else:
            brother_el = self.soup.find(id="product_description")
            self.description = brother_el.find_next_sibling("p").text
            return self.description

    def get_genre(self) -> data_model.Genre:
        if self.soup is None:
            raise ValueError(Product.none_soup_message)
        else:
            for a in self.soup.select("ul.breadcrumb a"):
                try:
                    genre = data_model.Genre(a.get_text(strip=True))
                    self.genre = genre.name
                    return self.genre
                except ValueError:
                    continue

            raise ValueError(Product.fail_find_message)


BookstoScrape.get_products_urls()
