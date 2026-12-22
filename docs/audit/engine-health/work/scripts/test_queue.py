"""Simulate handoffs in a temporary directory, without loading vehicle data."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('workflow', Path(__file__).with_name('queue.py'))
q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(q)


class Recovery(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for sub in ('scripts', 'results'):
            (self.root / sub).mkdir()
        self.m, self.tasks = q.load(q.WORK)

    def state(self):
        return q.evaluate(self.root, self.m, self.tasks)

    def save(self, key, state='done', **changes):
        done, _, _ = self.state()
        item = q.template(self.m, self.tasks[key], done)
        item.update(dict.fromkeys(q.FIELDS, 'synthetic'))
        item.update(state=state)
        if key == 'P01':
            script = self.root / 'scripts/P01.py'
            script.write_bytes(b'# synthetic')
            item['scripts'][script.name] = q.hashlib.sha256(script.read_bytes()).hexdigest()
        if key == 'F01':
            (self.root / 'FINAL.template.md').write_text('blank')
            (self.root / 'FINAL.md').write_text('synthetic')
        item.update(changes)
        (self.root / 'results' / (key + '.json')).write_text(json.dumps(item))

    def test_full_recovery(self):
        self.assertEqual(self.state()[2], ['P01'])
        for key in self.tasks:
            self.assertEqual(self.state()[2][0], key)
            self.save(key)
        self.assertEqual(len(self.state()[0]), len(self.tasks))
        self.assertFalse(self.state()[2])

    def test_block_retry_and_findings(self):
        self.save('P01', 'blocked')
        self.assertEqual(self.state()[2], [])
        self.save('P01', findings=[dict(id='P01.1', severity='low', claim='test',
                                       evidence='e', impact='i', action='a')])
        done, blocked, ready = self.state()
        self.assertEqual(ready[0], 'I01')
        self.save('I01')
        self.assertEqual(self.state()[2][0], 'S01')
        self.assertIn('P01.1', q.index(self.tasks, done, blocked))
        self.save('S01', 'blocked')
        self.assertEqual(self.state()[2][0], 'D01')

    def test_missing_evidence(self):
        self.save('P01', evidence='')
        with self.assertRaisesRegex(ValueError, 'missing evidence'):
            self.state()

    def test_stale_basis(self):
        self.save('P01')
        self.save('S01')
        self.save('P01', method='revised')
        with self.assertRaisesRegex(ValueError, 'S01: stale'):
            self.state()

    def test_modified_counter(self):
        self.save('P01')
        (self.root / 'scripts/P01.py').write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'changed script'):
            self.state()

    def test_wrong_order(self):
        (self.root / 'results/S01.json').write_text('{}')
        with self.assertRaisesRegex(ValueError, 'unfinished prerequisite'):
            self.state()

    def test_changed_manifest(self):
        self.save('P01')
        self.m['id'] = 'another snapshot'
        with self.assertRaisesRegex(ValueError, 'stale'):
            self.state()


if __name__ == '__main__':
    unittest.main()
