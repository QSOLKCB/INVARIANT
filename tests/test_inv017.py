from itertools import product
import unittest

from invariants.inv017 import Complement, new, move, reinforce

NAMES=('available','airborne','recovering','destroyed')


class ComplementTests(unittest.TestCase):
    def test_all_short_histories(self):
        alphabet=tuple(product(('a','b'),NAMES))
        histories=0
        for length in range(5):
            for history in product(alphabet, repeat=length):
                state=new(frozenset(('a','b')))
                oracle={'a':0,'b':0}
                for fighter,destination in history:
                    # Independent integer state-machine oracle.
                    old=oracle[fighter]; target=NAMES.index(destination)
                    valid=(old<3 and (target==3 or target==(old+1)%3))
                    before=state
                    if valid:
                        state=move(state,fighter,destination)
                        oracle[fighter]=target
                    else:
                        with self.assertRaises(ValueError):
                            move(state,fighter,destination)
                        self.assertIs(state,before)
                    self.assertEqual(tuple(getattr(state,name) for name in NAMES),
                        tuple(frozenset(f for f in oracle if oracle[f]==i) for i in range(4)))
                    self.assertEqual(sum(len(getattr(state,name)) for name in NAMES),2)
                histories+=1
        self.assertEqual(histories,4681)

    def test_reinforcement_and_loss(self):
        state=new(frozenset({'a'}))
        state=move(move(state,'a','airborne'),'a','destroyed')
        for i in range(10):
            state=reinforce(state,str(i))
        self.assertEqual(state.destroyed,frozenset({'a'}))
        self.assertEqual(len(state.available),10)
        self.assertEqual(len(state.initial)+len(state.reinforcements),11)
        for key in ('a','0',''):
            with self.assertRaises(ValueError):
                reinforce(state,key)
        with self.assertRaises(ValueError):
            move(state,'a','available')

    def test_reject_invalid_partitions(self):
        a=frozenset({'a'}); b=frozenset({'b'}); empty=frozenset()
        for args in ((a,empty,a,a), (a,empty,b), (a,empty,empty), (a,a,a),
                     ({'a'},empty,a), (frozenset({True}),empty,frozenset({True}))):
            with self.assertRaises(ValueError):
                Complement(*args)
        for fighter,destination in [('unknown','airborne'),('a','available'),('a',[])]:
            with self.assertRaises(ValueError):
                move(new(a),fighter,destination)

    def test_conservation_does_not_prove_event_freshness(self):
        state=new(frozenset({'a','b'}))
        launched=move(state,'a','airborne')
        with self.assertRaises(ValueError):
            move(launched,'a','airborne')
        returned=move(move(launched,'a','recovering'),'a','available')
        self.assertEqual(returned,state)
        # A stale launch can be accepted after recovery; same partition and count.
        self.assertEqual(move(returned,'a','airborne'),launched)
        # A wrong fighter can also be launched while preserving every count.
        wrong=move(state,'b','airborne')
        self.assertNotEqual(wrong,launched)
        self.assertEqual(tuple(len(getattr(wrong,n)) for n in NAMES),
                         tuple(len(getattr(launched,n)) for n in NAMES))
