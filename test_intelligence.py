import unittest
from intelligence import score


class Screening(unittest.TestCase):
    def sample(self):
        now=20000000
        rows=[]
        for i in range(60):
            for j,(side,qty,value) in enumerate([('BUY',1,1),('SELL',.5,.6),('SELL',.5,.6)]):
                rows.append(dict(mint=str(i),signature=str(i*3+j),side=side,quantity=qty,amount=value,timestamp=now-(91*86400 if i==0 else 500)+i*3+j))
        return rows

    def evaluate(self, rows):
        return score('test','SOL',rows,20000000)

    def test_partial(self):
        x=self.evaluate(self.sample())
        self.assertEqual(x['count'],59)
        self.assertFalse(x['reasons'])
        self.assertAlmostEqual(x['net'],59*.189)

    def test_concentration(self):
        rows=self.sample()
        rows[-1]['amount']=1000
        self.assertIn('Satu mint ≥40% laba',self.evaluate(rows)['reasons'])

    def test_unmatched(self):
        self.assertTrue(self.evaluate(self.sample()[1:])['reasons'])

    def test_costs(self):
        rows=self.sample()
        for r in rows:
            if r['side']=='SELL': r['amount']=.501
        self.assertLess(self.evaluate(rows)['net'],0)


if __name__=='__main__':
    unittest.main()
