import dns.resolver
from concurrent.futures import ThreadPoolExecutor, as_completed
from importlib import resources
from rich.progress import Progress, BarColumn, TextColumn, TimeElapsedColumn

from domrec.utils.console import console


# =========================
# Resolver
# =========================
def resolve_subdomain(target: str) -> str | None:
    try:
        dns.resolver.resolve(target, "A")
        return target
    except Exception:
        return None


# =========================
# Wordlist Loader
# =========================
def load_wordlist(wordlist_path: str | None = None) -> list[str]:
    """
    Load wordlist from:
    - custom path (if provided)
    - packaged wordlist (default)
    """
    if wordlist_path:
        with open(wordlist_path, "r", encoding="utf-8") as f:
            return [line.strip() for line in f if line.strip()]

    # default wordlist from package
    with resources.files("domrec.wordlists") \
            .joinpath("subdomains.txt") \
            .open("r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


# =========================
# DNS Bruteforce (SYNC)
# =========================
def dns_bruteforce(domain: str, wordlist: str | None = None, threads: int = 20) -> list[str]:
    results: list[str] = []

    words = load_wordlist(wordlist)
    targets = [f"{word}.{domain}" for word in words]

    console.print(
        f"[bold cyan][*][/bold cyan] DNS bruteforce started "
        f"([green]{len(targets)}[/green] candidates, "
        f"[yellow]{threads}[/yellow] threads)"
    )

    with Progress(
        TextColumn("[cyan]DNS[/cyan]"),
        BarColumn(),
        TextColumn("{task.completed}/{task.total}"),
        TextColumn("[green]{task.percentage:>3.0f}%[/green]"),
        TimeElapsedColumn(),
        transient=True,
    ) as progress:

        task = progress.add_task("Resolving", total=len(targets))

        with ThreadPoolExecutor(max_workers=threads) as executor:
            future_map = {
                executor.submit(resolve_subdomain, target): target
                for target in targets
            }

            for future in as_completed(future_map):
                result = future.result()
                progress.advance(task)

                if result:
                    console.print(f"[green][+] Found:[/green] {result}")
                    results.append(result)

    console.print(
        f"[bold green][✓][/bold green] DNS bruteforce finished "
        f"({len(results)} subdomains found)"
    )

    return results
