import aiohttp

SETTINGS = {"headers": {"Cookie": "sid=placeholder"}}


async def no_redirects(url, sid):
    session = aiohttp.ClientSession()
    await session.get(url, headers={"Cookie": sid}, allow_redirects=False)
    await session.post(url, cookies={"sid": sid}, allow_redirects=False)


async def no_forwarded_credential(url, token):
    session = aiohttp.ClientSession()
    await session.get(url, headers={"Authorization": token})
    await session.get(url, headers={"X-Note": "Cookie"})
    await session.get(url, headers={"X-Data": '{"a": 1, "cookie": 2}'})
    await session.get(url, headers={"Vary": "Cookie", "Accept": "*/*"})
    await session.get(url, cookies=None)
    await session.get(url, cookies={})
    await session.post(url, cookies=[])


async def head_default_no_redirects(url, sid):
    session = aiohttp.ClientSession()
    await session.head(url, headers={"Cookie": sid})
    await session.head(url, cookies={"sid": sid})


async def no_follow(url, sid):
    session = aiohttp.ClientSession()
    await session.get(url, headers={"Cookie": sid}, max_redirects=1)
    await session.post(url, cookies={"sid": sid}, max_redirects=1)


async def commented_out(url, token):
    session = aiohttp.ClientSession()
    await session.get(url, headers={
        # "Cookie": token,
        "Accept": "*/*",
    })


async def not_a_literal(url, sid, follow):
    session = aiohttp.ClientSession()
    await session.get(url, headers={"Cookie": sid}, allow_redirects=follow)
    await session.get(url, **SETTINGS)


def session_cookie_jar(sid):
    return aiohttp.ClientSession(cookies={"sid": sid})


class Client:
    def get(self, url, headers=None, cookies=None):
        return url, headers, cookies


def application_client(url, sid):
    return Client().get(url, headers={"Cookie": sid}, cookies={"sid": sid})
