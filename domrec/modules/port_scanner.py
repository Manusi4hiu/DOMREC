from __future__ import annotations

import socket
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Iterable, List

from rich.progress import (
    Progress,
    SpinnerColumn,
    BarColumn,
    TextColumn,
    TimeRemainingColumn,
)

COMMON_PORTS = [
    21, 22, 23, 25, 53, 80, 110,
    139, 143, 443, 445, 3306,
    3389, 8080
]


def scan_port(host: str, port: int, timeout: float = 2.0) -> int | None:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(timeout)
            sock.connect((host, port))
            return port
    except (socket.timeout, ConnectionRefusedError, OSError):
        return None


def scan_host_ports(
    host: str,
    ports: Iterable[int] = COMMON_PORTS,
    threads: int = 20,
    timeout: float = 2.0,
    show_progress: bool = True,
) -> List[int]:
    open_ports: List[int] = []
    ports = list(ports)

    progress = Progress(
        SpinnerColumn(),
        TextColumn("[bold cyan]{task.description}"),
        BarColumn(),
        TextColumn("{task.completed}/{task.total}"),
        TimeRemainingColumn(),
        transient=True,
    )

    task_id = None

    if show_progress:
        progress.start()
        task_id = progress.add_task(
            f"Scanning ports on {host}",
            total=len(ports),
        )

    with ThreadPoolExecutor(max_workers=threads) as executor:
        futures = {
            executor.submit(scan_port, host, port, timeout): port
            for port in ports
        }

        for future in as_completed(futures):
            result = future.result()
            if result is not None:
                open_ports.append(result)

            if show_progress and task_id is not None:
                progress.update(task_id, advance=1)

    if show_progress:
        progress.stop()

    return sorted(open_ports)
