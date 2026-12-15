import tarfile
import zipfile
from tarfile import TarFile


def s1(p):
    with tarfile.open(p) as tar:
        tar.extractall("d")


def s2(p):
    tar = tarfile.open(p)
    tar.extractall("d")


def s3(p):
    tar = tarfile.TarFile.open(p)
    tar.extractall("d")


def s4(p):
    with tarfile.TarFile(p) as tar:
        tar.extractall("d")


def s5(p):
    tarfile.open(p).extractall("d")


def s6(p):
    z = zipfile.ZipFile(p)
    z.extractall("d")


def s7(p):
    with zipfile.ZipFile(p) as z:
        z.extractall("d")
        z.extract("a", "d")


def s8(p):
    t = TarFile(p)
    for m in t.getmembers():
        t.extract(m, "d")


def s9(p):
    t = tarfile.open(p, "r:gz")
    t.extractall(path="d", filter="data")
