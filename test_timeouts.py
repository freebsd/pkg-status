import unittest

from timeouts import is_finished


class IsFinishedTest(unittest.TestCase):
    def test_finished_statuses(self):
        for status in ("stopped:done:", "stopped:crashed:", "done:",
                "crashed:err:"):
            self.assertTrue(is_finished(status), status)

    def test_unfinished_statuses(self):
        for status in ("parallel_build:", "trimming_ignore:", "sigint:"):
            self.assertFalse(is_finished(status), status)


if __name__ == '__main__':
    unittest.main()
