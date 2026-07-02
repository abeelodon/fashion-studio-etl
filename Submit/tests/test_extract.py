import unittest
from unittest.mock import patch, MagicMock, call
from bs4 import BeautifulSoup
from utils.extract import fetch_page, extract_products, scrape_main


SAMPLE_HTML = """
<html><body>
  <div class="collection-card">
    <h3 class="product-title">T-shirt Test</h3>
    <div class="price">$10.00</div>
    <p>Rating: 4.5 / 5</p>
    <p>3 Colors</p>
    <p>Size: M</p>
    <p>Gender: Men</p>
  </div>
  <div class="collection-card">
    <h3 class="product-title">Hoodie Test</h3>
    <div class="price">$20.00</div>
    <p>Rating: 3.9 / 5</p>
    <p>2 Colors</p>
    <p>Size: L</p>
    <p>Gender: Women</p>
  </div>
</body></html>
"""


class TestFetchPage(unittest.TestCase):

    @patch("utils.extract.requests.Session")
    def test_fetch_page_success(self, mock_session_class):
        mock_session = MagicMock()
        mock_response = MagicMock()
        mock_response.text = SAMPLE_HTML
        mock_response.raise_for_status = MagicMock()
        mock_session.get.return_value = mock_response

        soup = fetch_page("https://fashion-studio.dicoding.dev", mock_session)
        self.assertIsNotNone(soup)
        self.assertIsInstance(soup, BeautifulSoup)

    @patch("utils.extract.requests.Session")
    def test_fetch_page_request_exception(self, mock_session_class):
        import requests
        mock_session = MagicMock()
        mock_session.get.side_effect = requests.exceptions.RequestException("Connection error")

        soup = fetch_page("https://fashion-studio.dicoding.dev", mock_session)
        self.assertIsNone(soup)

    @patch("utils.extract.requests.Session")
    def test_fetch_page_general_exception(self, mock_session_class):
        mock_session = MagicMock()
        mock_session.get.side_effect = Exception("Unexpected error")

        soup = fetch_page("https://fashion-studio.dicoding.dev", mock_session)
        self.assertIsNone(soup)

    @patch("utils.extract.BeautifulSoup", side_effect=Exception("parse error"))
    @patch("utils.extract.requests.Session")
    def test_fetch_page_parse_exception(self, mock_session_class, mock_bs):
        mock_session = MagicMock()
        mock_response = MagicMock()
        mock_response.text = SAMPLE_HTML
        mock_response.raise_for_status = MagicMock()
        mock_session.get.return_value = mock_response

        soup = fetch_page("https://fashion-studio.dicoding.dev", mock_session)
        self.assertIsNone(soup)


class TestExtractProducts(unittest.TestCase):

    def setUp(self):
        self.soup = BeautifulSoup(SAMPLE_HTML, "html.parser")
        self.timestamp = "2025-01-01T00:00:00"

    def test_extract_products_returns_list(self):
        products = extract_products(self.soup, self.timestamp)
        self.assertIsInstance(products, list)

    def test_extract_products_count(self):
        products = extract_products(self.soup, self.timestamp)
        self.assertEqual(len(products), 2)

    def test_extract_products_fields(self):
        products = extract_products(self.soup, self.timestamp)
        first = products[0]
        self.assertIn("Title", first)
        self.assertIn("Price", first)
        self.assertIn("Rating", first)
        self.assertIn("Colors", first)
        self.assertIn("Size", first)
        self.assertIn("Gender", first)
        self.assertIn("Timestamp", first)

    def test_extract_products_title(self):
        products = extract_products(self.soup, self.timestamp)
        self.assertEqual(products[0]["Title"], "T-shirt Test")
        self.assertEqual(products[1]["Title"], "Hoodie Test")

    def test_extract_products_price(self):
        products = extract_products(self.soup, self.timestamp)
        self.assertEqual(products[0]["Price"], "10.00")

    def test_extract_products_timestamp(self):
        products = extract_products(self.soup, self.timestamp)
        self.assertEqual(products[0]["Timestamp"], self.timestamp)

    def test_extract_products_empty_soup(self):
        empty_soup = BeautifulSoup("<html><body></body></html>", "html.parser")
        products = extract_products(empty_soup, self.timestamp)
        self.assertEqual(products, [])

    def test_extract_products_select_exception(self):
        mock_soup = MagicMock()
        mock_soup.select.side_effect = Exception("select error")
        products = extract_products(mock_soup, self.timestamp)
        self.assertEqual(products, [])

    def test_extract_price_unavailable(self):
        html = """
        <html><body>
          <div class="collection-card">
            <h3 class="product-title">Test</h3>
            <div class="price">Price Unavailable</div>
            <p>Rating: 4.0 / 5</p>
            <p>3 Colors</p>
            <p>Size: M</p>
            <p>Gender: Men</p>
          </div>
        </body></html>
        """
        soup = BeautifulSoup(html, "html.parser")
        products = extract_products(soup, self.timestamp)
        self.assertEqual(products[0]["Price"], "Price Unavailable")


class TestScrapeMain(unittest.TestCase):

    @patch("utils.extract.fetch_page")
    @patch("utils.extract.requests.Session")
    def test_scrape_main_returns_list(self, mock_session_class, mock_fetch):
        soup = BeautifulSoup(SAMPLE_HTML, "html.parser")
        mock_fetch.side_effect = [soup] + [None] * 50
        mock_session_class.return_value = MagicMock()

        result = scrape_main()
        self.assertIsInstance(result, list)

    @patch("utils.extract.fetch_page")
    @patch("utils.extract.requests.Session")
    def test_scrape_main_collects_products(self, mock_session_class, mock_fetch):
        soup = BeautifulSoup(SAMPLE_HTML, "html.parser")
        mock_fetch.side_effect = [soup] + [None] * 50
        mock_session_class.return_value = MagicMock()

        result = scrape_main()
        self.assertIsNotNone(result)
        self.assertGreater(len(result), 0)

    @patch("utils.extract.requests.Session")
    def test_scrape_main_request_exception(self, mock_session_class):
        import requests
        mock_session_class.side_effect = requests.exceptions.RequestException("fail")

        result = scrape_main()
        self.assertIsNone(result)

    @patch("utils.extract.requests.Session")
    def test_scrape_main_general_exception(self, mock_session_class):
        mock_session_class.side_effect = Exception("unexpected")

        result = scrape_main()
        self.assertIsNone(result)

    @patch("utils.extract.fetch_page")
    @patch("utils.extract.requests.Session")
    def test_scrape_main_multiple_pages(self, mock_session_class, mock_fetch):
        soup = BeautifulSoup(SAMPLE_HTML, "html.parser")
        mock_fetch.side_effect = [soup, soup] + [None] * 49
        mock_session_class.return_value = MagicMock()

        result = scrape_main()
        self.assertIsNotNone(result)
        self.assertGreaterEqual(len(result), 2)


if __name__ == "__main__":
    unittest.main()