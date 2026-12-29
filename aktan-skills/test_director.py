import json
import runpy
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SKILLS = ROOT / 'skills'


class Director(unittest.TestCase):
    def test_routes(self):
        guide = (SKILLS / 'aktan-director/SKILL.md').read_text(encoding='utf8')
        for path in SKILLS.glob('*/SKILL.md'):
            if path.parent.name != 'aktan-director':
                self.assertIn(path.parent.name, guide)
        pin = json.loads((ROOT / 'superpowers.lock.json').read_text())
        for name in ['brainstorming', 'writing-plans', 'executing-plans',
                     'test-driven-development', 'systematic-debugging',
                     'verification-before-completion']:
            self.assertIn(name, pin['skills'])
            self.assertIn(name, guide)

    def test_metrics(self):
        analyze = runpy.run_path(str(SKILLS / 'aktan-analytics/scripts/reels.py'))['analyze']
        with tempfile.TemporaryDirectory() as temp:
            csv = Path(temp) / 'stats.csv'
            csv.write_text('ID;Дней после публикации;Продвижение;Охват;Сохранения\n'
                           'a;7;нет;3000;42\nb;7;нет;6000;60\nc;7;да;100;0\n'
                           'd;2;нет;100;1\ne;7;нет;0;1\nf;7;нет;1;\n'
                           'g;7;нет;1;1\ng;7;нет;1;1\n', encoding='utf-8-sig')
            result = analyze(csv)
            self.assertEqual(len(result['excluded']), 4)
            self.assertEqual(len(result['cohorts']), 3)
            self.assertEqual(result['cohorts'][-1]['median'], 12)
            self.assertEqual(result['cohorts'][-1]['per_1000'], [['a', 14], ['b', 10]])
            csv.write_text('ID\n', encoding='utf8')
            with self.assertRaises(ValueError):
                analyze(csv)
