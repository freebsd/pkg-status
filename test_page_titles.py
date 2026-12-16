import unittest

from page_titles import builds_title


class BuildsTitleTest(unittest.TestCase):
    def test_unfiltered(self):
        self.assertEqual(builds_title({}, latest=True), "Latest builds")

    def test_all(self):
        self.assertEqual(builds_title({'all': '1'}, latest=False),
                "All builds")

    def test_default_set(self):
        self.assertEqual(builds_title({'setname': 'default'}, latest=True),
                "Latest builds: set default")

    def test_empty_set_is_default(self):
        self.assertEqual(builds_title({'setname': ''}, latest=True),
                "Latest builds: set default")

    def test_filters_in_column_order(self):
        self.assertEqual(builds_title({'server': 'srv1', 'buildname': 'b1',
                'jailname': 'jail1', 'setname': 'set1'}, latest=False),
                "All builds: set set1, jail jail1, build b1, server srv1")

    def test_one_type(self):
        self.assertEqual(builds_title({'type': 'exp'}, latest=True),
                "Latest exp builds")

    def test_several_types(self):
        self.assertEqual(builds_title({'type': 'package,qat'}, latest=True),
                "Latest builds: types package, qat")

    def test_type_with_filters(self):
        self.assertEqual(builds_title({'type': 'exp', 'server': 'srv1',
                'all': '1'}, latest=False),
                "All exp builds: server srv1")

    def test_ignores_unknown_args(self):
        self.assertEqual(builds_title({'ptname': 'pt1'}, latest=True),
                "Latest builds")


if __name__ == '__main__':
    unittest.main()
