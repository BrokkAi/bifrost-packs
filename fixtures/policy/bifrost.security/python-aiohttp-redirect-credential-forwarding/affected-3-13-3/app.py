import aiohttp
from aiohttp import ClientSession, DigestAuthMiddleware, hdrs


async def profile(url, sid):
    session = aiohttp.ClientSession()
    return await session.get(url, headers={"Cookie": f"sid={sid}"})


async def upload(url, token, body):
    session = aiohttp.ClientSession()
    return await session.post(url, data=body, headers={"Proxy-Authorization": token})


async def fetch(url, sid):
    session = ClientSession()
    return await session.request("GET", url, headers={"Accept": "*/*", hdrs.COOKIE: sid})


async def once(url, sid):
    return await aiohttp.request("GET", url, headers={"cookie": sid})


def session_with_cookie(sid):
    return aiohttp.ClientSession(headers={"Cookie": sid})


async def per_request(url, sid):
    session = aiohttp.ClientSession()
    return await session.get(url, cookies={"sid": sid})


async def update(url, sid, body):
    session = aiohttp.ClientSession()
    return await session.put(url, data=body, cookies={"sid": sid}, allow_redirects=True)


def digest(login, password):
    return DigestAuthMiddleware(login, password)


def digest_session(login, password):
    auth = aiohttp.DigestAuthMiddleware(login, password, preemptive=False)
    return aiohttp.ClientSession(middlewares=(auth,))


async def head_follow(url, sid):
    session = aiohttp.ClientSession()
    return await session.head(url, cookies={"sid": sid}, allow_redirects=True)
