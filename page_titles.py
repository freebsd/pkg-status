"""Titles for the pages, after the site name base.html puts first."""

# The /builds filters other than "all" and "type", in the builds table's
# column order, with the word a title names each by. pkgstatus.py filters
# the query by these.
TITLE_FILTERS = (
    ('setname', 'set'),
    ('jailname', 'jail'),
    ('buildname', 'build'),
    ('server', 'server'),
)


def builds_title(args, latest):
    """Return the title of a /builds page.

    :param args: the request's query arguments, a mapping of name to value;
        names other than "type" and those in TITLE_FILTERS are left out
    :param latest: whether the page shows only the latest builds
    :return: such as "Latest exp builds: set default, server srv1"
    """
    types = args['type'].split(',') if 'type' in args else []
    words = ["Latest" if latest else "All"]
    if len(types) == 1:
        words.append(types[0])
    words.append("builds")

    filters = []
    for key, name in TITLE_FILTERS:
        if key in args:
            value = args[key]
            if key == 'setname' and value == '':
                value = 'default'
            filters.append(f"{name} {value}")
    if len(types) > 1:
        filters.append("types " + ", ".join(types))

    title = " ".join(words)
    if filters:
        title += ": " + ", ".join(filters)
    return title
