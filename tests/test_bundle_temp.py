import unittest
from unittest.mock import patch

from scripts.packaging import bundle_temp


class BundleCleanupTests(unittest.TestCase):
    def test_retries_windows_file_lock(self):
        locked = PermissionError()
        locked.winerror = 5
        with patch.object(bundle_temp.shutil, 'rmtree', side_effect=[locked, None]) as remove, \
                patch.object(bundle_temp.time, 'sleep') as sleep:
            bundle_temp.remove_bundle('test-copy')
        self.assertEqual(remove.call_count, 2)
        sleep.assert_called_once()

    def test_persistent_lock_and_unrelated_errors_propagate(self):
        for code, now in [(32, 16), (2, 0)]:
            error = OSError()
            error.winerror = code
            with self.subTest(code=code), \
                    patch.object(bundle_temp.shutil, 'rmtree', side_effect=error) as remove, \
                    patch.object(bundle_temp.time, 'monotonic', side_effect=[0, now]), \
                    self.assertRaises(OSError):
                bundle_temp.remove_bundle('test-copy')
            remove.assert_called_once()
