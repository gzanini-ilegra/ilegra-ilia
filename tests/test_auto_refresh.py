import os
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import auto_refresh
from update_documentation import snapshot


def age(path, seconds=3600):
    old = time.time() - seconds
    os.utime(path, (old, old))


class TrackedFilesTests(unittest.TestCase):
    def test_tracked_files_match_the_documentation_signature(self):
        expected = {key for key in snapshot(ROOT) if not key.startswith('directory:')}
        self.assertEqual(set(auto_refresh.tracked_files(ROOT)), expected)


class SyncDecisionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.root = base / 'source'
        (self.root / 'skills/generalistas').mkdir(parents=True)
        (self.root / 'docs').mkdir()
        self.note = self.root / 'docs/note.md'
        self.note.write_text('one', encoding='utf-8')
        age(self.note)
        self.folder = base / 'state'
        self.folder.mkdir()
        self.log = auto_refresh.Log(base / 'log.txt')
        self.calls = []
        self.behavior = 'ok'

    def tearDown(self):
        self.tmp.cleanup()

    def pipeline(self, root, host, log):
        self.calls.append(host)
        if self.behavior == 'fail':
            raise RuntimeError('simulated failure')
        if self.behavior == 'marker':
            (Path(root) / '.ilia').mkdir(exist_ok=True)
            (Path(root) / '.ilia/project.json').write_text('{"rewritten": true}', encoding='utf-8')
        if self.behavior == 'user-edit':
            self.note.write_text('edited during the refresh', encoding='utf-8')
            age(self.note)

    def run_sync(self, **options):
        options.setdefault('quiet_seconds', 60)
        return auto_refresh.sync(self.root, self.folder, self.log, host='claude', pipeline_fn=self.pipeline, **options)

    def edit(self, text, aged=True):
        self.note.write_text(text, encoding='utf-8')
        if aged:
            age(self.note)

    def test_first_run_only_records_a_baseline(self):
        self.assertEqual(self.run_sync()['action'], 'baseline')
        self.assertEqual(self.calls, [])
        self.assertEqual(self.run_sync()['action'], 'up_to_date')

    def test_settled_edit_refreshes_once(self):
        self.run_sync()
        self.edit('two')
        self.assertEqual(self.run_sync()['action'], 'synced')
        self.assertEqual(self.calls, ['claude'])
        self.assertEqual(self.run_sync()['action'], 'up_to_date')
        self.assertEqual(self.calls, ['claude'])

    def test_files_still_being_edited_wait(self):
        self.run_sync()
        self.edit('two', aged=False)
        self.assertEqual(self.run_sync()['action'], 'editing')
        self.assertEqual(self.calls, [])
        age(self.note)
        self.assertEqual(self.run_sync()['action'], 'synced')

    def test_failure_is_not_retried_until_the_files_change_again(self):
        self.run_sync()
        self.behavior = 'fail'
        self.edit('two')
        self.assertEqual(self.run_sync()['action'], 'failed')
        self.assertEqual(self.run_sync()['action'], 'waiting_after_failure')
        self.assertEqual(len(self.calls), 1)
        self.edit('three')
        self.assertEqual(self.run_sync()['action'], 'failed')
        self.assertEqual(len(self.calls), 2)
        self.behavior = 'ok'
        self.edit('four')
        self.assertEqual(self.run_sync()['action'], 'synced')

    def test_force_refreshes_even_when_nothing_changed(self):
        self.run_sync()
        self.assertEqual(self.run_sync(force=True)['action'], 'synced')
        self.assertEqual(self.calls, ['claude'])

    def test_installer_rewriting_the_marker_is_not_a_new_edit(self):
        self.run_sync()
        self.behavior = 'marker'
        self.edit('two')
        self.assertEqual(self.run_sync()['action'], 'synced')
        self.assertEqual(self.run_sync()['action'], 'up_to_date')
        self.assertEqual(len(self.calls), 1)

    def test_edit_made_during_the_refresh_triggers_another_run(self):
        self.run_sync()
        self.behavior = 'user-edit'
        self.edit('two')
        self.assertEqual(self.run_sync()['action'], 'synced')
        self.behavior = 'ok'
        self.assertEqual(self.run_sync()['action'], 'synced')
        self.assertEqual(len(self.calls), 2)

    def test_marker_rewritten_just_now_does_not_delay_the_refresh(self):
        marker = self.root / '.ilia/project.json'
        marker.parent.mkdir()
        marker.write_text('{}', encoding='utf-8')
        self.run_sync()
        self.edit('two')
        marker.write_text('{"fresh": true}', encoding='utf-8')
        self.assertEqual(self.run_sync()['action'], 'synced')

    def test_dry_run_changes_nothing(self):
        self.run_sync()
        self.edit('two')
        self.assertEqual(self.run_sync(dry_run=True)['action'], 'would_refresh')
        self.assertEqual(self.calls, [])
        self.assertEqual(self.run_sync()['action'], 'synced')

    def test_generated_documentation_files_are_ignored(self):
        generated = self.root / 'DOCUMENTACAO.md'
        generated.write_text('generated', encoding='utf-8')
        age(generated)
        self.run_sync()
        generated.write_text('regenerated', encoding='utf-8')
        age(generated)
        self.assertEqual(self.run_sync()['action'], 'up_to_date')

    def test_status_reports_pending_changes(self):
        self.assertIsNone(auto_refresh.status(self.root, self.folder)['pending_changes'])
        self.run_sync()
        self.assertFalse(auto_refresh.status(self.root, self.folder)['pending_changes'])
        self.edit('two')
        self.assertTrue(auto_refresh.status(self.root, self.folder)['pending_changes'])


class FileLockTests(unittest.TestCase):
    def test_only_one_holder_at_a_time(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = auto_refresh.FileLock(Path(tmp) / 'lock')
            second = auto_refresh.FileLock(Path(tmp) / 'lock')
            self.assertTrue(first.acquire())
            self.assertFalse(second.acquire())
            first.release()
            self.assertTrue(second.acquire())
            second.release()


if __name__ == '__main__':
    unittest.main()
