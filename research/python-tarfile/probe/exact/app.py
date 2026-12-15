import re
import logging
import ftplib
import tarfile
import zipfile


def c1():
    t = tarfile.TarFile("x")
    t.extractall("d")


def c2():
    z = zipfile.ZipFile("x")
    z.extractall("d")


def c3():
    tar = tarfile.open("x")
    tar.extractall("d")


def ctl():
    ftp = ftplib.FTP()
    ftp.login("u", "p")


def rx(s):
    p = re.compile("a+")
    p.search(s)


def lg():
    log = logging.getLogger("x")
    log.info("y")


def chained():
    tarfile.open("x").extractall("d")
    zipfile.ZipFile("x").extractall("d")
    re.compile("a+").search("s")
