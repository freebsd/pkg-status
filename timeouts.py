"""Deciding when an unfinished build has timed out.

Poudriere rewrites a running build's snap.elapsed every few seconds, so
started + snap.elapsed is the wall-clock time of its last update. A
build whose updates stopped without poudriere marking it finished is
stuck, and is given a status of its own so the gatherer stops updating it.
"""

# Statuses the gatherer stops updating a build at.
FINISHED_PREFIXES = ("stopped", "done", "crashed")

# A fetched build whose last update is this old has stopped.
SHORT_TIMEOUT = 2 * 60 * 60
# Any unfinished build whose last update is this old, fetched or not.
BACKSTOP_TIMEOUT = 21 * 24 * 60 * 60


def is_finished(status):
    """Return whether the gatherer stops updating a build with this status.

    :param status: a build's status, such as "stopped:done:"
    """
    return status.startswith(FINISHED_PREFIXES)


def last_update(build):
    """Return the epoch time of a build's last update.

    :param build: a build dict with an epoch "started" and, where
        poudriere wrote one, a "snap"["elapsed"] in seconds, each an int or
        a string of one
    :return: started + snap.elapsed, or started where there is no elapsed
    """
    elapsed = build.get('snap', {}).get('elapsed')
    if elapsed is None:
        return int(build['started'])
    return int(build['started']) + int(elapsed)


def timed_out_status(status):
    """Return the status a timed-out build is stored with.

    It is the "stopped:<last status>" poudriere sets when a bulk ends,
    with "timeout:" after it to show the gatherer set it.

    :param status: the unfinished status the build had, such as
        "trimming_ignore:"
    """
    if not status.endswith(':'):
        status += ':'
    return f"stopped:{status}timeout:"


def heartbeat_stopped(build, now):
    """Return whether a just-fetched build has stopped updating.

    Only a build with a snap.elapsed has a heartbeat to judge.

    :param build: the fetched build dict, as for last_update()
    :param now: the gatherer's epoch time at the fetch
    """
    if is_finished(build['status']):
        return False
    if build.get('snap', {}).get('elapsed') is None:
        return False
    return now - last_update(build) > SHORT_TIMEOUT


def backstop_expired(build, now):
    """Return whether an unfinished build has gone too long without update.

    :param build: a stored build dict, as for last_update()
    :param now: the gatherer's epoch time at this run
    """
    if is_finished(build['status']):
        return False
    return now - last_update(build) > BACKSTOP_TIMEOUT
