import os

from archive_os import chmod as chmod_entry
from archive_os import open as open_entry


def chmod_positional(path):
    os.chmod(path, 0o600)
    os.chmod(path, 0o640)
    os.chmod(path, 0o650)
    os.chmod(path, 0o660)
    os.chmod(path, 0o666)


def chmod_keyword(path):
    os.chmod(path, mode=0o600)
    os.chmod(path, mode=0o640)
    os.chmod(path, mode=0o650)
    os.chmod(path, mode=0o660)
    os.chmod(path, mode=0o666)


def open_positional(path):
    flags = os.O_WRONLY | os.O_CREAT
    os.close(os.open(path, flags, 0o600))
    os.close(os.open(path, flags, 0o640))
    os.close(os.open(path, flags, 0o650))
    os.close(os.open(path, flags, 0o660))
    os.close(os.open(path, flags, 0o666))


def open_keyword(path):
    flags = os.O_WRONLY | os.O_CREAT
    os.close(os.open(path, flags, mode=0o600))
    os.close(os.open(path, flags, mode=0o640))
    os.close(os.open(path, flags, mode=0o650))
    os.close(os.open(path, flags, mode=0o660))
    os.close(os.open(path, flags, mode=0o666))


def local_lookalikes(path):
    flags = os.O_WRONLY | os.O_CREAT
    chmod_entry(path, 0o660)
    chmod_entry(path, mode=0o666)
    open_entry(path, flags, 0o660)
    open_entry(path, flags, mode=0o666)
