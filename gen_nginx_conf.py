#!/usr/bin/env python3
"""Generate the nginx config that fronts pkg-status from servers.txt.

Each server is served at /<name>/ from its poudriere host, named as the
gatherer names it (servers.server_short); everything else goes to the web
app. Hostnames are resolved per request, so a host that is down or not yet
resolvable does not stop nginx starting.

With PKGSTATUS_PROXY_SERVER unset or empty nothing is proxied: every request
goes to the web app, which redirects /<server>/ to the poudriere host.

Usage: gen_nginx_conf.py <servers.txt> <output.conf>
"""
import os
import re
import sys

from servers import parse_server_line, server_short

WEB_UPSTREAM = "web:5000"
RESOLVER = "127.0.0.11"

HOST_RE = re.compile(r'[A-Za-z0-9_-][A-Za-z0-9._-]*(:[0-9]+)?')

HEAD = f"""\
# Generated from servers.txt by gen_nginx_conf.py; do not edit.
resolver {RESOLVER} valid=30s ipv6=off;

server {{
    listen 80;
    client_max_body_size 1m;
    absolute_redirect off;
"""

SERVER = """\
    location = /{name} {{ return 301 /{name}/; }}
    location ^~ /{name}/ {{
        set $upstream {host};
        rewrite ^/{name}/(.*)$ /$1 break;
        proxy_set_header Host $upstream;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_pass http://$upstream;
        proxy_redirect http://$upstream/ /{name}/;
    }}
"""

TAIL = f"""\
    location / {{
        set $web {WEB_UPSTREAM};
        proxy_set_header Host $http_host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_pass http://$web;
    }}
}}
"""


def generate(lines, err):
    """Return the nginx config for the servers.txt lines.

    :param lines: iterable of servers.txt lines
    :param err: file to report skipped lines to
    :raises ValueError: when two different hosts share one server name
    """
    hosts = {}
    for line in lines:
        try:
            parsed = parse_server_line(line)
        except ValueError as e:
            print(f"Skipping servers.txt line: {e}", file=err)
            continue
        if parsed is None:
            continue
        host = parsed[1]
        if not HOST_RE.fullmatch(host):
            print(f"Skipping servers.txt line: bad host {host!r}", file=err)
            continue
        name = server_short(host)
        if hosts.setdefault(name, host) != host:
            raise ValueError(
                f"{hosts[name]} and {host} are both named {name!r}")
    conf = HEAD
    for name, host in hosts.items():
        conf += SERVER.format(name=name, host=host)
    return conf + TAIL


def main(argv):
    """Write the config for the servers file argv[1] to argv[2].

    The servers are routed only when PKGSTATUS_PROXY_SERVER is set.

    :return: the exit status: 0, 1 when the file is unreadable or two hosts
        share a name, 2 on bad usage
    """
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        if os.environ.get("PKGSTATUS_PROXY_SERVER"):
            with open(argv[1]) as f:
                conf = generate(f, sys.stderr)
        else:
            conf = generate([], sys.stderr)
    except (OSError, ValueError) as e:
        print(f"gen_nginx_conf: {e}", file=sys.stderr)
        return 1
    with open(argv[2], "w") as f:
        f.write(conf)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
