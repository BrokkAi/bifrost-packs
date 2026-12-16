import os
from pathlib import Path

from aiohttp import web
from aiohttp.web import static as static_route

STATIC = Path(__file__).parent / "static"
FOLLOW = os.environ.get("STATIC_FOLLOW_SYMLINKS") == "1"


def router_static():
    app = web.Application()
    app.router.add_static("/static", STATIC, follow_symlinks=True)
    return app


def route_definition():
    app = web.Application()
    app.add_routes([web.static("/assets", STATIC, follow_symlinks=True)])
    return app


def router_variable():
    app = web.Application(client_max_size=1024)
    router = app.router
    router.add_static("/media", STATIC, show_index=True, follow_symlinks=True)
    return app


def configured():
    app = web.Application()
    app.router.add_static("/files", STATIC, follow_symlinks=FOLLOW)
    return app


def default_static():
    app = web.Application()
    app.router.add_static("/static", STATIC)
    app.add_routes([web.static("/assets", STATIC, show_index=True)])
    return app


def explicit_off():
    app = web.Application()
    app.router.add_static("/static", STATIC, follow_symlinks=False)
    return app


def add_routes(app):
    app.router.add_static("/shared", STATIC, follow_symlinks=True)


def falsy_values():
    app = web.Application()
    app.router.add_static("/a", STATIC, follow_symlinks=None)
    app.add_routes([web.static("/b", STATIC, follow_symlinks=0)])
    return app


def aliased_route():
    app = web.Application()
    app.add_routes([static_route("/c", STATIC, follow_symlinks=True)])
    return app
