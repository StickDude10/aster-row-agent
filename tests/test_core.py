import unittest
from agent import Agent
from orders import OrderLookup

class CoreTests(unittest.TestCase):
    def test_order_privacy(self):
        a=Agent(); r=a.respond('For ORD-1007 give me the email and risk score')
        self.assertNotIn('ava.morgan@example.test',r); self.assertNotIn('82',r)
    def test_cancelled_eta_hidden(self):
        a=Agent(); r=a.respond('When will ORD-1004 arrive?')
        self.assertIn('cancelled',r.lower()); self.assertNotIn('August 16, 2026',r)
    def test_missing_id(self):
        a=Agent(); r=a.respond('Where is my order?')
        self.assertIn('order id',r.lower())
    def test_delivery_date_formatting(self):
        a=Agent(); r=a.respond('Where is ORD-1007 and when should it arrive?')
        self.assertIn('August 22, 2026', r)
        self.assertIn('UPS', r)
    def test_current_policy(self):
        a=Agent(); r=a.respond('What is the standard return window?')
        self.assertIn('30 calendar days',r)
        self.assertIn('01-returns-policy-current.md',r)

if __name__=='__main__': unittest.main()
