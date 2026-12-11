"""Calls that share a name, arity, or literal shape with os.chmod and os.open."""

import os
import archive_os


class Client:
    def fetch(self, path, retries):
        return path, retries

    def open(self, path, flags, mode=0o777):
        return path, flags, mode


def client_factory():
    return Client()


def unrelated_calls(path, value, client, flags):
    rounded = round(value, 2)
    fetched = client.fetch(path, 3)
    sent = client_factory().send(path, 5)
    opened = client.open(path, flags, 0o666)
    os.chmod(path, 0o600)
    return rounded, fetched, sent, opened


def project_module_lookalikes(path, flags):
    archive_os.chmod(path, 0o660)
    archive_os.chmod(path, mode=0o666)
    archive_os.open(path, flags, 0o666)
    archive_os.open(path, flags, mode=0o777)


def wrapped_lookalikes(path, client):
    usage = "pass (path, os.chmod) pairs with an owner-only mode"
    template = """apply(", os, ")"""
    (client).fetch(path, 0o777)
    return usage, template
