"""Parsing of servers.txt lines and naming of the servers they list."""


def server_short(host):
    """Return the unique server name for a host as listed in servers.txt.

    The name is the host's first DNS label, with "-<port>" appended when
    the host carries a ":<port>", so the same machine on two ports is two
    servers. It never holds ":", which build ids use as a delimiter.

    :param host: "name.example.org" or "name.example.org:81"
    """
    name, _, port = host.partition(':')
    short = name.split('.')[0]
    if port:
        short += f"-{port}"
    return short


def parse_server_line(line):
    """Parse one servers.txt line of the form type:host[:port].

    :param line: the raw line, newline included
    :return: (type, host) with host as "name" or "name:port", or None for
        a blank or "#" comment line
    :raises ValueError: on a missing type or host, or a port that is not
        an integer from 1 to 65535
    """
    line = line.strip()
    if not line or line.startswith('#'):
        return None
    fields = line.split(':')
    if len(fields) not in (2, 3):
        raise ValueError(f"expected type:host[:port]: {line!r}")
    server_type, host = fields[0], fields[1]
    if not server_type or not host:
        raise ValueError(f"missing type or host: {line!r}")
    if len(fields) == 3:
        port = fields[2]
        if not (port.isascii() and port.isdigit() and 1 <= int(port) <= 65535):
            raise ValueError(f"bad port {port!r}: {line!r}")
        host = f"{host}:{int(port)}"
    return server_type, host
