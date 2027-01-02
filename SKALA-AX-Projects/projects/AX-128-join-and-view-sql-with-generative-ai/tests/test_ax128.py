import unittest
from pathlib import Path
from src.engine import run


class T(unittest.TestCase):
    def test(self):
        base = Path(__file__).resolve().parents[1]
        r = run(str(base / "data" / "sample_input.json"), str(base / "output"))
        self.assertEqual(r["query_count"], 3)
        self.assertEqual(r["valid_count"], 3)
        self.assertIn("CREATE VIEW v_order_detail", r["queries"][1]["sql"])
        self.assertIn("JOIN orders ON orders.customer_id = customers.id", r["queries"][0]["sql"])
        self.assertTrue((base / "output" / "generated_queries.sql").exists())
        self.assertTrue((base / "output" / "report.html").exists())


if __name__ == "__main__":
    unittest.main()
