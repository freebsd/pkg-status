import unittest

from timeouts import (BACKSTOP_TIMEOUT, SHORT_TIMEOUT, backstop_expired,
        heartbeat_stopped, is_finished, last_update, timed_out_status)

# default:default:main-armv7:peb87cb7f3aa2_s48d92db080:ampere2 as served
# by its poudriere, stuck since 2024-12-18.
AMPERE2_STARTED = 1734512499
AMPERE2_ELAPSED = 1078
# 2026-12-15 00:00:00 UTC
NOW = 1797292800


def build(status, started, elapsed=None):
    b = {'status': status, 'started': started}
    if elapsed is not None:
        b['snap'] = {'elapsed': elapsed}
    return b


class IsFinishedTest(unittest.TestCase):
    def test_finished_statuses(self):
        for status in ("stopped:done:", "stopped:crashed:", "done:",
                "crashed:err:", "stopped:trimming_ignore:timeout:"):
            self.assertTrue(is_finished(status), status)

    def test_unfinished_statuses(self):
        for status in ("parallel_build:", "trimming_ignore:", "sigint:"):
            self.assertFalse(is_finished(status), status)


class LastUpdateTest(unittest.TestCase):
    def test_started_plus_elapsed(self):
        self.assertEqual(
                last_update(build("x:", AMPERE2_STARTED, AMPERE2_ELAPSED)),
                AMPERE2_STARTED + AMPERE2_ELAPSED)

    def test_no_snap_is_started(self):
        self.assertEqual(last_update(build("x:", 1000)), 1000)

    def test_string_values(self):
        self.assertEqual(last_update({'status': "x:", 'started': "1000",
            'snap': {'elapsed': "5"}}), 1005)

    def test_snap_without_elapsed_is_started(self):
        self.assertEqual(
                last_update({'status': "x:", 'started': 1000,
                    'snap': {'now': 5}}), 1000)


class TimedOutStatusTest(unittest.TestCase):
    def test_keeps_last_status(self):
        self.assertEqual(timed_out_status("trimming_ignore:"),
                "stopped:trimming_ignore:timeout:")

    def test_status_without_trailing_colon(self):
        self.assertEqual(timed_out_status("building"),
                "stopped:building:timeout:")


class HeartbeatStoppedTest(unittest.TestCase):
    def test_ampere2_stuck_build(self):
        self.assertTrue(heartbeat_stopped(
            build("trimming_ignore:", AMPERE2_STARTED, AMPERE2_ELAPSED),
            NOW))

    def test_live_build(self):
        self.assertFalse(heartbeat_stopped(
            build("parallel_build:", NOW - 86400, 86400 - 5), NOW))

    def test_boundary_is_more_than_two_hours(self):
        self.assertEqual(SHORT_TIMEOUT, 2 * 60 * 60)
        at = build("parallel_build:", NOW - SHORT_TIMEOUT, 0)
        self.assertFalse(heartbeat_stopped(at, NOW))
        self.assertTrue(heartbeat_stopped(at, NOW + 1))

    def test_no_snap_never_short(self):
        self.assertFalse(heartbeat_stopped(build("parallel_build:", 0), NOW))

    def test_finished_never(self):
        self.assertFalse(heartbeat_stopped(
            build("stopped:done:", AMPERE2_STARTED, AMPERE2_ELAPSED), NOW))


class BackstopExpiredTest(unittest.TestCase):
    def test_three_weeks(self):
        self.assertEqual(BACKSTOP_TIMEOUT, 21 * 24 * 60 * 60)

    def test_under_three_weeks_kept(self):
        self.assertFalse(backstop_expired(
            build("parallel_build:", NOW - 5 * 3600, 0), NOW))

    def test_boundary_is_more_than_three_weeks(self):
        at = build("parallel_build:", NOW - BACKSTOP_TIMEOUT, 0)
        self.assertFalse(backstop_expired(at, NOW))
        self.assertTrue(backstop_expired(at, NOW + 1))

    def test_heartbeat_extends(self):
        self.assertFalse(backstop_expired(
            build("parallel_build:", NOW - 30 * 86400, 29 * 86400), NOW))

    def test_no_snap_uses_started(self):
        self.assertTrue(backstop_expired(
            build("parallel_build:", NOW - BACKSTOP_TIMEOUT - 1), NOW))

    def test_started_zero(self):
        self.assertTrue(backstop_expired(build("parallel_build:", 0), NOW))

    def test_finished_never(self):
        self.assertFalse(backstop_expired(build("stopped:done:", 0), NOW))


if __name__ == '__main__':
    unittest.main()
