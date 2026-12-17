"""Archive-entry helpers whose names and signatures mirror os.chmod and os.open."""

ENTRY_MODES = {}


def chmod(path, mode):
    ENTRY_MODES[path] = mode


def open(path, flags, mode=0o777):
    ENTRY_MODES[path] = mode
    return flags
