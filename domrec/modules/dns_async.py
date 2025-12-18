import asyncio
import socket
import aiodns
from rich.progress import Progress, BarColumn, TextColumn, TimeElapsedColumn

from domrec.utils.console import console


# =========================
# Single DNS Resolve
# =========================
async def _resolve(resolver: aiodns.DNSResolver, fqdn: str) -> str | None:
    try:
        await resolver.gethostbyname(fqdn, socket.AF_INET)
        return fqdn
    except Exception:
        return None


# =========================
# Async DNS Bruteforce
# =========================
async def dns_bruteforce_async(
    domain: str,
    words: list[str],
    concurrency: int = 500
) -> list[str]:

    resolver = aiodns.DNSResolver()
    semaphore = asyncio.Semaphore(concurrency)
    results: list[str] = []

    targets = [f"{w}.{domain}" for w in words]

    console.print(
        f"[bold cyan][*][/bold cyan] Async DNS bruteforce started "
        f"([green]{len(targets)}[/green] candidates, "
        f"[yellow]{concurrency}[/yellow] concurrency)"
    )

    async def worker(fqdn: str, progress, task_id):
        async with semaphore:
            result = await _resolve(resolver, fqdn)
            progress.advance(task_id)

            if result:
                console.print(f"[green][+] Found:[/green] {result}")
                results.append(result)

    with Progress(
        TextColumn("[cyan]Async DNS[/cyan]"),
        BarColumn(),
        TextColumn("{task.completed}/{task.total}"),
        TextColumn("[green]{task.percentage:>3.0f}%[/green]"),
        TimeElapsedColumn(),
        transient=True,
    ) as progress:

        task = progress.add_task("Resolving", total=len(targets))

        await asyncio.gather(
            *(worker(t, progress, task) for t in targets)
        )

    console.print(
        f"[bold green][✓][/bold green] Async DNS bruteforce finished "
        f"({len(results)} subdomains found)"
    )

    return results
