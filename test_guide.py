import ast
import tempfile
import unittest
from pathlib import Path
from models import AbstractEntity, Catalog, PairMap, Hero, Item, Ability
from session import Session, Favorites

ROOT = Path(__file__).resolve().parent


class GuideTests(unittest.TestCase):
    def setUp(self):
        self.catalog = Catalog(ROOT / 'assets')

    def test_map(self):
        mapping = PairMap([('first', 1), ('second', 2)])
        mapping['first'] = 3
        mapping['third'] = 4
        self.assertEqual(mapping['first'], 3)
        self.assertEqual(len(mapping), 3)
        self.assertEqual(mapping.get('missing', 0), 0)

    def test_objects_and_assets(self):
        self.assertEqual(len(self.catalog.heroes), 44)
        self.assertEqual(len(self.catalog.items), 173)
        self.assertEqual(len(self.catalog.events), 67)
        for hero in self.catalog.heroes:
            self.assertIsInstance(hero, AbstractEntity)
            self.assertIsInstance(hero, Hero)
            self.assertEqual(len(hero['skills']), 4)
            self.assertTrue((ROOT / hero['portrait']).is_file())
            for ability in hero['skills']:
                self.assertIsInstance(ability, Ability)
                self.assertTrue((ROOT / ability['icon']).is_file())
            for rec in hero['build'] + hero['counter']:
                self.assertIsInstance(self.catalog.item_by_id(rec['itemId']), Item)
        for item in self.catalog.items + self.catalog.events:
            self.assertTrue((ROOT / item['icon']).is_file())

    def test_special_methods(self):
        a, b = self.catalog.heroes[:2]
        self.assertNotEqual(a, b)
        self.assertTrue(a < b)
        self.assertEqual(str(a), a.name)
        self.assertIn('Hero', repr(a))
        self.assertGreater(len(a), 0)
        self.assertGreater(len(list(a)), 0)
        old = a.name
        a.name = 'test'
        self.assertEqual(a.name, 'test')
        a.name = old

    def test_search_filters(self):
        self.assertEqual(self.catalog.find_heroes('хейз')[0].name, 'Haze')
        self.assertEqual(self.catalog.find_heroes('', ['Haze'])[0].name, 'Haze')
        self.assertEqual(len(self.catalog.find_items(tier=5)), 17)
        self.assertEqual(len(self.catalog.find_items(tier=4, event=True)), 18)
        self.assertEqual(self.catalog.find_items('письмо санте', event=True)[0].name,
                         'Letter to Santa')
        self.assertEqual(self.catalog.find_items('письмо санте'), [])

    def test_favorites(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'favorites.json'
            store = Favorites(path)
            store.toggle('Haze')
            self.assertIn('Haze', Favorites(path).names)
            store.toggle('Haze')
            self.assertNotIn('Haze', Favorites(path).names)

    def test_report(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'report.txt'
            session = Session('Student', path)
            session.finish()
            session.finish()
            report = path.read_text(encoding='utf-8')
            self.assertEqual(report.count('Student'), 1)
            self.assertIn('time_in', report)
            self.assertIn('time_out', report)
            self.assertIn(session['time_in'].strftime(Session.FORMAT), report)
            Session('Second', path).finish()
            self.assertIn('Student', path.read_text(encoding='utf-8'))
            self.assertIn('Second', path.read_text(encoding='utf-8'))

    def test_no_dict(self):
        for filename in ['main.py', 'models.py', 'session.py']:
            tree = ast.parse((ROOT / filename).read_text(encoding='utf-8'))
            for node in ast.walk(tree):
                self.assertNotIsInstance(node, (ast.Dict, ast.DictComp))
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    self.assertNotEqual(node.func.id, 'dict')


if __name__ == '__main__':
    unittest.main()
