import os as system_os
from os import O_CREAT, O_WRONLY, chmod
from os import (
    chmod as set_mode,
    open as open_fd,
)


def module_alias(path):
    system_os.chmod(path, mode=0o666)
    system_os.close(system_os.open(path, O_WRONLY | O_CREAT, mode=0o664))


def imported_name(path):
    chmod(path, 0o707)
    chmod(path, 0o700)


def imported_alias(path):
    set_mode(path, 0o777)
    set_mode(path, mode=0o620)
    set_mode(path, mode=0o640)
    system_os.close(open_fd(path, O_WRONLY | O_CREAT, 0o666))
    system_os.close(open_fd(path, O_WRONLY | O_CREAT, mode=0o622))
    system_os.close(open_fd(path, O_WRONLY | O_CREAT, mode=0o600))
