import asyncio
import httpx
from rich.progress import Progress, BarColumn, TextColumn, TimeElapsedColumn

from domrec.utils.console import console


# =========================
# Single Host Probe
# =========================
async def _probe_single(client: httpx.AsyncClient, host: str) -> str | None:
    for scheme in ("https", "http"):
        url = f"{scheme}://{host}"
        try:
            r = await client.get(url)
            if r.status_code < 500:
                return url
        except Exception:
            continue
    return None


# =========================
# Async HTTP Probe (with Progress)
# =========================
async def probe_http_async(hosts: set[str] | list[str], concurrency: int = 200) -> list[str]:
    alive: list[str] = []

    limits = httpx.Limits(
        max_connections=concurrency,
        max_keepalive_connections=concurrency,
    )
    timeout = httpx.Timeout(5)

    console.print(
        f"[bold cyan][*][/bold cyan] HTTP probing started "
        f"([green]{len(hosts)}[/green] hosts, "
        f"[yellow]{concurrency}[/yellow] concurrency)"
    )

    async with httpx.AsyncClient(limits=limits, timeout=timeout, follow_redirects=True) as client:
        semaphore = asyncio.Semaphore(concurrency)

        async def wrapped_probe(host: str, progress, task_id):
            async with semaphore:
                result = await _probe_single(client, host)
                progress.advance(task_id)

                if result:
                    console.print(f"[green][+] Alive:[/green] {result}")
                    alive.append(result)

        with Progress(
            TextColumn("[cyan]HTTP[/cyan]"),
            BarColumn(),
            TextColumn("{task.completed}/{task.total}"),
            TextColumn("[green]{task.percentage:>3.0f}%[/green]"),
            TimeElapsedColumn(),
            transient=True,
        ) as progress:

            task = progress.add_task("Probing", total=len(hosts))

            await asyncio.gather(
                *(wrapped_probe(h, progress, task) for h in hosts)
            )

    console.print(
        f"[bold green][✓][/bold green] HTTP probing finished "
        f"({len(alive)} alive hosts)"
    )

    return alive
