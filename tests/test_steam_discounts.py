import io
import json
import unittest
from unittest.mock import patch

import steam_discounts


SAMPLE_HTML = """
<a href="https://store.steampowered.com/app/10/Game/" data-ds-appid="10" class="search_result_row ds_collapse_flag">
  <span class="title">Example Game</span>
  <div class="discount_pct">-75%</div>
  <div class="discount_original_price">$19.99</div>
  <div class="discount_final_price">$4.99</div>
</a>
<a href="https://store.steampowered.com/app/20/Full_Price/" data-ds-appid="20" class="search_result_row">
  <span class="title">Full Price</span>
</a>
"""


class SteamDiscountParserTests(unittest.TestCase):
    def test_parses_discount_rows(self):
        parser = steam_discounts.SteamDiscountHTMLParser()
        parser.feed(SAMPLE_HTML)

        self.assertEqual(len(parser.discounts), 1)
        discount = parser.discounts[0]
        self.assertEqual(discount.app_id, 10)
        self.assertEqual(discount.title, "Example Game")
        self.assertEqual(discount.discount_percent, 75)
        self.assertEqual(discount.original_price, "$19.99")
        self.assertEqual(discount.final_price, "$4.99")

    def test_fetch_discounts_reads_results_html(self):
        payload = json.dumps({"results_html": SAMPLE_HTML}).encode()
        response = io.BytesIO(payload)
        response.__enter__ = lambda stream: stream
        response.__exit__ = lambda *args: None

        with patch("urllib.request.urlopen", return_value=response):
            discounts = steam_discounts.fetch_discounts(limit=5)

        self.assertEqual([discount.title for discount in discounts], ["Example Game"])

    def test_json_output(self):
        output = io.StringIO()
        steam_discounts.write_json([steam_discounts.Discount(10, "Example Game", 75, "$19.99", "$4.99", "url")], output)

        self.assertEqual(json.loads(output.getvalue())[0]["discount_percent"], 75)


if __name__ == "__main__":
    unittest.main()
