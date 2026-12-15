import aiohttp


async def profile(url, sid):
    async with aiohttp.ClientSession() as session:
        return await session.get(url, headers={"Cookie": f"sid={sid}"})


async def per_request(url, sid):
    async with aiohttp.ClientSession() as session:
        async with session.get(url, cookies={"sid": sid}) as response:
            return await response.text()
