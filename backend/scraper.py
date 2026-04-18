import asyncio
import re
from typing import List, Optional
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
from backend.tools.product_schema import ProductResult

class DarazScraper:
    def __init__(self):
        self.base_url = "https://www.daraz.pk"

    async def scrape(self, query: str, max_price: Optional[int] = None) -> List[ProductResult]:
        try:
            encoded_query = query.replace(" ", "+")
            url = f"{self.base_url}/catalog/?q={encoded_query}"

            async with async_playwright() as p:
                browser = await p.chromium.launch(
                    headless=True,
                    args=["--no-sandbox", "--disable-dev-shm-usage"]
                )
                page = await browser.new_page()
                await page.goto(url, wait_until="load")
                await page.wait_for_selector('[data-qa-locator="product-item"]', timeout=15000)

                html = await page.content()
                await browser.close()

            soup = BeautifulSoup(html, 'html.parser')
            products = []

            product_items = soup.select('[data-qa-locator="product-item"]')
            if not product_items:
                # Fallback to gridItem
                product_items = soup.select('div.gridItem')

            for item in product_items[:8]:  # Max 8 products
                try:
                    # Name
                    name_elem = item.select_one('.RfADt > a')
                    name = name_elem.text.strip() if name_elem else "Unknown"

                    # Price
                    price_elem = item.select_one('.aBrP0')
                    price_text = price_elem.text.strip() if price_elem else ""
                    price = self._extract_price(price_text)

                    # Original price
                    original_price_elem = item.select_one('.IutEZ')
                    original_price = None
                    if original_price_elem:
                        original_price_text = original_price_elem.text.strip()
                        original_price = self._extract_price(original_price_text)
                    else:
                        original_price = price

                    # Discount
                    discount_elem = item.select_one('.IcOsH')
                    discount = 0
                    if discount_elem:
                        discount_text = discount_elem.text.strip()
                        discount_match = re.search(r'(\d+)', discount_text)
                        if discount_match:
                            discount = int(discount_match.group(1))

                    # Rating
                    rating_elem = item.select_one('.qzqFl')
                    rating = 0.0
                    if rating_elem:
                        try:
                            rating = float(rating_elem.text.strip())
                        except ValueError:
                            pass

                    # Reviews
                    reviews_elem = item.select_one('._6uN7R')
                    reviews = 0
                    if reviews_elem:
                        reviews_text = reviews_elem.text.strip()
                        reviews_match = re.search(r'(\d+)', reviews_text)
                        if reviews_match:
                            reviews = int(reviews_match.group(1))

                    # Product URL
                    url_elem = item.select_one('.RfADt > a')
                    product_url = ""
                    if url_elem and url_elem.get('href'):
                        product_url = url_elem['href']
                        if product_url.startswith('/'):
                            product_url = f"{self.base_url}{product_url}"

                    # Image URL
                    img_elem = item.select_one('img[data-src]') or item.select_one('img[src]')
                    image_url = ""
                    if img_elem:
                        image_url = img_elem.get('data-src') or img_elem.get('src') or ""

                    # Filter by max_price
                    if max_price and price > max_price:
                        continue

                    product = ProductResult(
                        name=name,
                        price=price,
                        original_price=original_price,
                        discount_percent=discount,
                        rating=rating,
                        reviews_count=reviews,
                        product_url=product_url,
                        image_url=image_url,
                        source="daraz"
                    )
                    products.append(product)

                except Exception as e:
                    continue

            # Sort by discount_percent DESC, then rating DESC
            products.sort(key=lambda p: (-p.discount_percent if p.discount_percent else 0, -p.rating if p.rating else 0))

            print(f"[SCRAPER] Found {len(products)} products for: {query}")
            return products

        except Exception as e:
            print(f"[SCRAPER] Error scraping {query}: {e}")
            return []

    def _extract_price(self, text: str) -> int:
        if not text:
            return 0
        # Remove Rs., commas, spaces
        cleaned = re.sub(r'Rs\.?\s*', '', text)
        cleaned = re.sub(r'[,\s]', '', cleaned)
        try:
            return int(cleaned)
        except ValueError:
            return 0