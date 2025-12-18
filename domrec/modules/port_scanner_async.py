import asyncio


COMMON_PORTS = [
    21, 22, 23, 25,
    53, 80, 110, 143,
    443, 445, 3306,
    3389, 8080, 8443
]


async def scan_port(host, port, semaphore, timeout=2):
    async with semaphore:
        try:
            reader, writer = await asyncio.wait_for(
                asyncio.open_connection(host, port),
                timeout=timeout
            )
            writer.close()
            await writer.wait_closed()
            return port
        except:
            return None


async def scan_ports_async(
    host,
    ports=None,
    concurrency=200
):
    if ports is None:
        ports = COMMON_PORTS

    semaphore = asyncio.Semaphore(concurrency)
    tasks = []

    for port in ports:
        tasks.append(
            scan_port(host, port, semaphore)
        )

    results = await asyncio.gather(*tasks)
    return sorted([p for p in results if p])
