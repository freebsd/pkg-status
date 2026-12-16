"""Which build statuses the gatherer stops updating."""

# Statuses the gatherer stops updating a build at.
FINISHED_PREFIXES = ("stopped", "done", "crashed")


def is_finished(status):
    """Return whether the gatherer stops updating a build with this status.

    :param status: a build's status, such as "stopped:done:"
    """
    return status.startswith(FINISHED_PREFIXES)
