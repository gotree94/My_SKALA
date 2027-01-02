# generated_test_order_service.py (AI 코딩 보조 생성 산출물)
import unittest
from generated_order_service import create_order, transition_status, apply_discount


class GeneratedTest(unittest.TestCase):
    def test_req_01_정상_생성(self):
        self.assertEqual(create_order({'customer_id': 'C1', 'items': [{'sku': 'A', 'qty': 2, 'price': 1000}, {'sku': 'B', 'qty': 1, 'price': 500}]}), {'status': 'ok', 'total': 2500, 'item_count': 2})

    def test_req_01_빈_아이템_거부(self):
        self.assertEqual(create_order({'customer_id': 'C1', 'items': []}), {'status': 'error', 'reason': 'empty_items'})

    def test_req_02_created__paid(self):
        self.assertEqual(transition_status({'current': 'created', 'next': 'paid'}), {'status': 'ok', 'next': 'paid'})

    def test_req_02_created__shipped_거부(self):
        self.assertEqual(transition_status({'current': 'created', 'next': 'shipped'}), {'status': 'error', 'reason': 'invalid_transition'})

    def test_req_02_paid__shipped(self):
        self.assertEqual(transition_status({'current': 'paid', 'next': 'shipped'}), {'status': 'ok', 'next': 'shipped'})

    def test_req_03_gold_10_(self):
        self.assertEqual(apply_discount({'amount': 10000, 'tier': 'gold'}), {'status': 'ok', 'discounted': 9000, 'rate': 0.1})

    def test_req_03_unknown_등급_거부(self):
        self.assertEqual(apply_discount({'amount': 10000, 'tier': 'vvip'}), {'status': 'error', 'reason': 'unknown_tier'})

    def test_req_03_음수_금액_거부(self):
        self.assertEqual(apply_discount({'amount': -1, 'tier': 'silver'}), {'status': 'error', 'reason': 'invalid_amount'})

if __name__ == '__main__':
    unittest.main()
