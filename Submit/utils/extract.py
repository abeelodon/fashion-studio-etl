import requests
from bs4 import BeautifulSoup
from datetime import datetime


BASE_URL = "https://fashion-studio.dicoding.dev"


def fetch_page(url, session):
    """Fetch a single page and return BeautifulSoup object."""
    try:
        response = session.get(url, timeout=10)
        response.raise_for_status()
        return BeautifulSoup(response.text, "html.parser")
    except requests.exceptions.RequestException as e:
        print(f"Error fetching page {url}: {e}")
        return None
    except Exception as e:
        print(f"An error occurred while parsing page {url}: {e}")
        return None


def extract_products(soup, timestamp):
    """Extract product data from a BeautifulSoup object."""
    products = []
    try:
        product_cards = soup.select(".collection-card")
        for card in product_cards:
            try:
                title = card.select_one("h3.product-title")
                title = title.text.strip() if title else None

                price_tag = card.select_one(".price")
                if price_tag:
                    price_text = price_tag.text.strip()
                    if price_text.startswith("$"):
                        price = price_text.replace("$", "").strip()
                    else:
                        price = price_text  # e.g. "Price Unavailable"
                else:
                    price = None

                rating_tag = card.select_one("p")
                rating = None
                colors = None
                size = None
                gender = None

                detail_paragraphs = card.select("p")
                for p in detail_paragraphs:
                    text = p.text.strip()
                    if text.startswith("Rating:"):
                        rating = text.replace("Rating:", "").strip()
                    elif text.startswith("Colors:") or "Colors" in text:
                        colors = text
                    elif text.startswith("Size:"):
                        size = text
                    elif text.startswith("Gender:"):
                        gender = text

                products.append({
                    "Title": title,
                    "Price": price,
                    "Rating": rating,
                    "Colors": colors,
                    "Size": size,
                    "Gender": gender,
                    "Timestamp": timestamp,
                })
            except Exception as e:
                print(f"Error extracting product card: {e}")
                continue
    except Exception as e:
        print(f"Error selecting product cards: {e}")
    return products


def scrape_main(url=BASE_URL, start_page=1):
    """Scrape all pages from the fashion studio website."""
    products = []
    timestamp = datetime.now().isoformat()

    try:
        session = requests.Session()
        for page in range(start_page, 51):
            if page == 1:
                page_url = url
            else:
                page_url = f"{url}/page{page}"

            print(f"Scraping page {page}: {page_url}")
            soup = fetch_page(page_url, session)
            if soup is None:
                print(f"Skipping page {page} due to fetch error.")
                continue

            page_products = extract_products(soup, timestamp)
            if not page_products:
                print(f"No products found on page {page}, stopping.")
                break

            products.extend(page_products)
            print(f"  Found {len(page_products)} products. Total so far: {len(products)}")

        return products

    except requests.exceptions.RequestException as e:
        print(f"Error fetching website: {e}")
        return None
    except Exception as e:
        print(f"An error occurred during scraping: {e}")
        return None