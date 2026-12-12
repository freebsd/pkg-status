import io
import os
import tempfile
import unittest
from unittest import mock

from gen_nginx_conf import generate, main


def gen(text):
    err = io.StringIO()
    conf = generate(io.StringIO(text), err)
    return conf, err.getvalue()


class GenerateTest(unittest.TestCase):
    def test_server_routes_to_its_host(self):
        conf, _ = gen("exp:poudriere1.example.org\n")
        self.assertIn("location ^~ /poudriere1/ {", conf)
        self.assertIn("set $upstream poudriere1.example.org;", conf)

    def test_port_host_is_its_own_server(self):
        conf, _ = gen("exp:host1.example.org\ntest:host1.example.org:81\n")
        self.assertIn("location ^~ /host1/ {", conf)
        self.assertIn("location ^~ /host1-81/ {", conf)
        self.assertIn("set $upstream host1.example.org:81;", conf)

    def test_host_redirect_stays_under_the_server_path(self):
        conf, _ = gen("test:host1.example.org:81\n")
        self.assertIn("proxy_redirect http://$upstream/ /host1-81/;", conf)

    def test_bare_server_path_redirects_to_slash(self):
        conf, _ = gen("exp:a.example.org\n")
        self.assertIn("location = /a { return 301 /a/; }", conf)

    def test_redirect_keeps_the_address_the_client_used(self):
        conf, _ = gen("")
        self.assertIn("absolute_redirect off;", conf)

    def test_everything_else_goes_to_web(self):
        conf, _ = gen("")
        self.assertIn("location / {", conf)
        self.assertIn("proxy_pass http://$web;", conf)

    def test_comments_and_blanks_are_skipped(self):
        conf, err = gen("# c\n\nexp:a.example.org\n")
        self.assertIn("/a/", conf)
        self.assertEqual(err, "")

    def test_bad_line_is_skipped_with_a_message(self):
        conf, err = gen("nonsense\nexp:a.example.org\n")
        self.assertIn("/a/", conf)
        self.assertIn("nonsense", err)

    def test_host_with_unsafe_characters_is_skipped(self):
        conf, err = gen("exp:a;b.example.org\nexp:ok.example.org\n")
        self.assertNotIn("a;b", conf)
        self.assertIn("/ok/", conf)
        self.assertIn("a;b", err)

    def test_host_with_an_empty_first_label_is_skipped(self):
        conf, err = gen("exp:.example.org\nexp:ok.example.org\n")
        self.assertNotIn("location ^~ // {", conf)
        self.assertIn(".example.org", err)

    def test_underscore_host_the_gatherer_accepts_is_routed(self):
        conf, _ = gen("exp:my_host.example.org\n")
        self.assertIn("location ^~ /my_host/ {", conf)

    def test_same_host_twice_is_one_route(self):
        conf, _ = gen("exp:a.example.org\ntest:a.example.org\n")
        self.assertEqual(conf.count("location ^~ /a/ {"), 1)

    def test_same_short_name_on_two_hosts_is_an_error(self):
        with self.assertRaises(ValueError) as cm:
            gen("exp:a.x.example.org\nexp:a.y.example.org\n")
        self.assertIn("a.x.example.org", str(cm.exception))
        self.assertIn("a.y.example.org", str(cm.exception))


class MainTest(unittest.TestCase):
    def run_main(self, env):
        with tempfile.TemporaryDirectory(prefix="claude-gennginx.") as d:
            src, dst = os.path.join(d, "servers.txt"), os.path.join(d, "out")
            with open(src, "w") as f:
                f.write("exp:a.example.org\n")
            with mock.patch.dict(os.environ, env, clear=True):
                self.assertEqual(main(["gen", src, dst]), 0)
            with open(dst) as f:
                return f.read()

    def test_routes_servers_when_proxy_server_is_set(self):
        conf = self.run_main({"PKGSTATUS_PROXY_SERVER": "http://localhost:1"})
        self.assertIn("location ^~ /a/ {", conf)

    def test_routes_nothing_when_proxy_server_is_unset(self):
        conf = self.run_main({})
        self.assertNotIn("location ^~ /a/", conf)
        self.assertIn("location / {", conf)

    def test_routes_nothing_when_proxy_server_is_empty(self):
        conf = self.run_main({"PKGSTATUS_PROXY_SERVER": ""})
        self.assertNotIn("location ^~ /a/", conf)


if __name__ == "__main__":
    unittest.main()
