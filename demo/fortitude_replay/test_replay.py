"""Run from this directory with python -B -m unittest -v."""
import json
import unittest
from decimal import Decimal as D
from pathlib import Path
from html.parser import HTMLParser
import re
from make_examples import CashBook, planned_quantity, samples

HERE = Path(__file__).parent


class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.book = CashBook(1000000,20)

    def test_planned_quantity(self):
        self.assertEqual(planned_quantity(1000000,100,5,18360000,20),900)
        self.assertEqual(planned_quantity(1000000,100,5,18360000,40),859)
        self.assertEqual(planned_quantity(1000000,100,5,1000,20),0)

    def test_exact_costs(self):
        self.assertTrue(self.book.post('BUY',10,100,'T+1','Test'))
        self.assertTrue(self.book.post('SELL',10,110,'T+6','Test'))
        self.assertEqual(self.book.balance,D('1000095.80'))
        self.assertEqual(self.book.shares,0)

    def test_fees_block_purchase(self):
        book=CashBook(1000,20)
        self.assertFalse(book.post('BUY',10,100,'T+1','Test'))
        self.assertEqual((book.shares,book.balance,len(book.fills)),(0,1000,0))

    def test_selling_short_rejected(self):
        self.assertFalse(self.book.post('SELL',10,100,'T+1','Test'))
        self.assertEqual(self.book.balance,1000000)

    def test_deferred_exit_retains_shares(self):
        self.book.post('BUY',900,100,'T+1','Buy')
        self.assertFalse(self.book.post('SELL',900,95,'T+2','Blocked',tradable=False))
        self.assertEqual(self.book.shares,900)
        self.assertEqual(self.book.balance,909820)
        self.assertIsNone(self.book.close_equity())
        self.assertEqual(self.book.close_equity(98),998020)
        with self.assertRaises(ValueError):
            self.book.report()
        self.assertTrue(self.book.post('SELL',900,85,'T+3','Reopened'))
        self.assertEqual(self.book.report()['net'],-13833)

    def test_case_numbers(self):
        first,second,third=samples()['cases']
        self.assertEqual(first["ticket"]["net"],4131)
        self.assertEqual(second["ticket"]["net"],-7545.6)
        self.assertEqual(first['ticket']['fills'][0],second['ticket']['fills'][0])
        self.assertEqual(first['symbols'],second['symbols'])
        self.assertIsNone(third['ticket'])
        self.assertTrue(all(c['decision']=='STAY OUT' for c in third['symbols']))

    def test_no_fractional_or_invalid_fills(self):
        for quantity,price in [(0,100),(-1,5),(2.5,50),(20,-7),(5,"nan"),(10,"90.456")]:
            with self.assertRaises(ValueError):
                self.book.post('BUY',quantity,price,'T','Test')
        self.assertEqual(self.book.balance,1000000)

    def test_artifacts_match(self):
        payload=json.loads((HERE/'example.json').read_text(encoding='utf-8'))
        self.assertEqual(payload,samples())
        page=(HERE/'Fortitude-Replay.html').read_text(encoding='utf-8')
        self.assertIn('const defaults='+json.dumps(payload,ensure_ascii=False)+';',page)
        self.assertNotIn('/*EXAMPLES*/',page)
        class Parser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.ids=[]
            def handle_starttag(self,tag,attrs):
                if 'id' in dict(attrs):
                    self.ids.append(dict(attrs)['id'])
        parser=Parser()
        parser.feed(page)
        self.assertEqual(len(parser.ids),len(set(parser.ids)))
        dynamic={'first','late','delay','bps','pointer'}
        for ref in re.findall(r"el\('([A-Za-z0-9]+)'\)",page):
            self.assertIn(ref,set(parser.ids)|dynamic)

if __name__=='__main__':
    unittest.main()
