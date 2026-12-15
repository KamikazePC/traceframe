import json, unittest
from pathlib import Path
from build import report
root=Path(__file__).resolve().parents[1]/'example'

class Evidence(unittest.TestCase):
    def test_example(self):
        self.assertIn('verified',report(root,json.loads((root/'claims.json').read_text())))
        for i in (0,2,4):
            self.assertEqual(json.loads((root/f'check{i}/diff.json').read_text())['changed'],0)
        for i in (1,3):
            x,y=[json.loads((root/f'{d}/{i}.json').read_text())['animations'][0] for d in ('original','rebuild')]
            for k in ('timing','frames','type'): self.assertEqual(x[k],y[k])

    def test_rejection(self):
        claim=dict(kind='fact',text='test',sources=['reference.html#L1'])
        for change in [dict(sources=[]),dict(sources=['reference.html#L999']),
                       dict(sources=['original/0.json#/fake']),dict(kind='inference',confidence='high',why='test'),
                       dict(mechanism=True),dict(kind='comparison')]:
            with self.subTest(change=change),self.assertRaises((ValueError,KeyError)):
                report(root,[claim|change])

if __name__=='__main__': unittest.main()
