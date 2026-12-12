import unittest

from servers import parse_server_line, server_short


class ServerShortTest(unittest.TestCase):
    def test_portless_is_first_label(self):
        self.assertEqual(server_short("host1.example.org"), "host1")

    def test_port_is_appended(self):
        self.assertEqual(server_short("host1.example.org:81"), "host1-81")

    def test_single_label_with_port(self):
        self.assertEqual(server_short("host1:81"), "host1-81")


class ParseServerLineTest(unittest.TestCase):
    def test_type_and_host(self):
        self.assertEqual(parse_server_line("exp:host2.example.org\n"),
                ("exp", "host2.example.org"))

    def test_type_host_port(self):
        self.assertEqual(
                parse_server_line("test:host1.example.org:81\n"),
                ("test", "host1.example.org:81"))

    def test_comment_and_blank_are_skipped(self):
        self.assertIsNone(parse_server_line("# exp:foo\n"))
        self.assertIsNone(parse_server_line("  # exp:foo\n"))
        self.assertIsNone(parse_server_line("\n"))

    def test_bad_port_raises(self):
        for line in ("test:host:", "test:host:abc", "test:host:0",
                "test:host:70000", "test:host:81:82"):
            with self.subTest(line=line):
                with self.assertRaises(ValueError):
                    parse_server_line(line)

    def test_missing_host_raises(self):
        for line in ("exp", "exp:", ":host"):
            with self.subTest(line=line):
                with self.assertRaises(ValueError):
                    parse_server_line(line)


if __name__ == "__main__":
    unittest.main()
