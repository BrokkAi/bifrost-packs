try:
    import yaml
except ImportError:
    yaml = None

try:
    import tomllib
except ModuleNotFoundError:
    pass

try:
    from _distutils_hack import remove_shim
except (ImportError, AttributeError):
    pass


def remove(path, os):
    try:
        os.remove(path)
    except FileNotFoundError:
        # Already gone, which is what we wanted.
        pass


def size(os, fd):
    try:
        return os.get_terminal_size(fd)
    except OSError:  # not a terminal
        pass


def close(handle):
    try:
        handle.close()
    except OSError as ignored:
        pass


def replace(path, os):
    try:
        os.unlink(path)
    except FileNotFoundError:
        pass
    os.symlink("target", path)


def ensure(path, os):
    try:
        os.mkdir(path)
    except FileExistsError:
        pass


def terminate(os, pid, signal):
    try:
        os.killpg(pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def provision(client, name):
    try:
        client.describe_db_instances(DBInstanceIdentifier=name)
    except client.exceptions.DBInstanceNotFoundFault:
        pass
    else:
        raise SystemExit(f"{name} already exists")
    client.create_db_instance(DBInstanceIdentifier=name)


def forget(api, key, errors):
    try:
        api.delete(key)
    except (errors.NotFound, ProcessLookupError):
        pass
