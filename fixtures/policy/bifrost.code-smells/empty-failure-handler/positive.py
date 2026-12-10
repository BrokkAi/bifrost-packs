def run(task):
    try:
        task()
    except:
        pass


def parse(text):
    try:
        return int(text)
    except ValueError:
        pass
    return None


def interrupt(task):
    try:
        task()
    except KeyboardInterrupt:
        pass


def unfinished(task):
    try:
        task()
    except OSError:
        # TODO: report this to the caller
        pass


def first(items):
    try:
        return next(iter(items))
    except StopIteration:
        ...


def broad(task):
    try:
        task()
    except (ImportError, OSError) as error:
        print(error)
    except Exception:
        pass


try:
    import optional_dependency
except ImportError:
    # TODO: report the missing dependency
    pass


try:
    import optional_dependency
except (ImportError, Exception):
    pass


def chmod(binary):
    try:
        binary.chmod(0o755)
    except OSError:
        pass


def remove(os, path):
    try:
        os.remove(path)
    except (OSError, FileNotFoundError):
        pass


def kill(os, pid, signal):
    try:
        os.killpg(pid, signal.SIGKILL)
    except (ProcessLookupError, Exception):
        pass


def lookup(api, key, errors):
    try:
        api.delete(key)
    except errors.NotFound:
        # TODO: tell the caller the key was missing
        pass


def cleanup(os, path):
    try:
        os.remove(path)
    except FileNotFoundError:
        # FIXME: a missing file here means an earlier step failed
        pass


def retry(task):
    try:
        task()
    except RuntimeError as lastNotFoundError:
        pass


def unlink(os, path):
    try:
        os.unlink(path)
    except (FileNotFoundError, PermissionError):
        pass


def forget(api, key, errors):
    try:
        api.delete(key)
    except (errors.NotFound, ProcessLookupError):
        pass


def discard(os, path):
    try:
        os.remove(path)
    except FileNotFoundError, PermissionError:
        pass


def discard_continued(os, path):
    try:
        os.remove(path)
    except FileNotFoundError \
            , ValueError:
        pass


def discard_grouped(os, path):
    try:
        os.remove(path)
    except (FileNotFoundError), ValueError:
        pass


def discard_called(os, path, get_error):
    try:
        os.remove(path)
    except get_error("a:b"), FileNotFoundError:
        pass
