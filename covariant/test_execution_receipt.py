import unittest
from copy import deepcopy
from covariant.execution_receipt import evaluate, replay

class ExecutionReceiptTests(unittest.TestCase):
    def test_replay(self):
        p = "a"*64
        a = dict(passport=p,environment="host",origin="peer",event="1",route="a",elapsed_ns=10)
        b = dict(a,event="2",route="b",elapsed_ns=20)
        c = evaluate(p,"host",[a,b,a])
        self.assertEqual(len(c["records"]),2)
        self.assertEqual(c["records"][-1]["state_after"],{"I":42,"E":4,"theta":2})
        self.assertEqual(replay(p,"host",c,c["head"]),c)
        for bad in (dict(a,elapsed_ns=True),dict(a,environment="other"),dict(a,elapsed_ns=11)):
            with self.assertRaises(ValueError):
                evaluate(p,"host",[a,bad])
        tampered = deepcopy(c)
        tampered["records"][0]["tau"]["payload"]["evidence"]["elapsed_ns"]=11
        with self.assertRaises(ValueError):
            replay(p,"host",tampered,c["head"])
        with self.assertRaises(ValueError):
            replay(p,"host",c,"0"*64)
