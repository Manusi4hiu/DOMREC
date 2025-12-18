#!/usr/bin/env python3
# ==========================================================
# DOMREC - Domain Reconnaissance Tool
# Author : manusi4hiu
# ==========================================================

DOMREC_LOGO = r"""
 _______                                                        
/       \                                                       
$$$$$$$  |  ______   _____  ____    ______    ______    _______ 
$$ |  $$ | /      \ /     \/    \  /      \  /      \  /       |
$$ |  $$ |/$$$$$$  |$$$$$$ $$$$  |/$$$$$$  |/$$$$$$  |/$$$$$$$/ 
$$ |  $$ |$$ |  $$ |$$ | $$ | $$ |$$ |  $$/ $$    $$ |$$ |      
$$ |__$$ |$$ \__$$ |$$ | $$ | $$ |$$ |      $$$$$$$$/ $$ \_____ 
$$    $$/ $$    $$/ $$ | $$ | $$ |$$ |      $$       |$$       |
$$$$$$$/   $$$$$$/  $$/  $$/  $$/ $$/        $$$$$$$/  $$$$$$$/ 

        Domain Reconnaissance
"""

import argparse
import asyncio

from domrec.modules.crtsh import crtsh_enum
from domrec.modules.dns_bruteforce import dns_bruteforce, load_wordlist
from domrec.modules.dns_async import dns_bruteforce_async
from domrec.modules.http_probe import probe_http
from domrec.modules.http_async import probe_http_async
from domrec.modules.port_scanner import scan_host_ports
from domrec.modules.port_scanner_async import scan_ports_async
from domrec.modules.service_fingerprint import fingerprint_service
from domrec.modules.tech_detect import detect_tech
from domrec.modules.report_html import generate_html_report
from domrec.modules.export_json import export_to_json
from domrec.utils.console import console


# ==========================================================
# Banner
# ==========================================================
def banner():
    console.print(f"[bold cyan]{DOMREC_LOGO}[/bold cyan]")
    console.print("[bold white]Author:[/bold white] manusi4hiu\n")


# ==========================================================
# Utils
# ==========================================================
def save_results(filename, data):
    with open(filename, "w", encoding="utf-8") as f:
        for item in sorted(data):
            f.write(item + "\n")


# ==========================================================
# Arg Parser
# ==========================================================
def parse_args():
    parser = argparse.ArgumentParser(
        prog="domrec",
        usage="",
        formatter_class=argparse.RawTextHelpFormatter,
        description="Domain reconnaissance & attack surface mapping tool",
    epilog = """
    Examples:
      # Basic scan
      domrec -d example.com

      # Custom wordlist
      domrec -d example.com -w wordlists/subdomains.txt

      # Async DNS & HTTP
      domrec -d example.com --async

      # Skip HTTP probing
      domrec -d example.com --no-http

      # Port scanning
      domrec -d example.com --scan-ports

      # Async port scan
      domrec -d example.com --scan-ports --async-ports

      # Port scan + fingerprint
      domrec -d example.com --scan-ports --fingerprint

      # Detect web technologies
      domrec -d example.com --tech-detect

      # Full aggressive scan
      domrec -d example.com --async --scan-ports --async-ports --fingerprint --tech-detect

      # Generate HTML report
      domrec -d example.com --async --scan-ports --html-report report.html

      # Export JSON report
      domrec -d example.com --json result.json
    """
    )

    parser.add_argument("-d", "--domain", required=True, help="Target domain")
    parser.add_argument("-w", "--wordlist", help="Custom subdomain wordlist")
    parser.add_argument("-t", "--threads", type=int, default=20, help="Threads (default: 20)")

    parser.add_argument("--async", dest="use_async", action="store_true", help="Async DNS & HTTP")
    parser.add_argument("--no-http", action="store_true", help="Skip HTTP probing")

    parser.add_argument("--scan-ports", action="store_true", help="Enable port scanning")
    parser.add_argument("--async-ports", action="store_true", help="Async port scanning")
    parser.add_argument("--fingerprint", action="store_true", help="Service fingerprinting")
    parser.add_argument("--tech-detect", action="store_true", help="Web tech detection")

    parser.add_argument("-o", "--output", default="subdomains.txt", help="Save subdomains")
    parser.add_argument("--html-report", help="Generate HTML report")
    parser.add_argument("--json", help="Export JSON report")

    return parser.parse_args()


# ==========================================================
# Main
# ==========================================================
def main():
    args = parse_args()
    banner()

    domain = args.domain
    threads = args.threads

    console.rule("[bold green]Target Information[/bold green]")
    console.print(f"[+] Domain   : {domain}")
    console.print(f"[+] Threads  : {threads}")
    console.print(f"[+] Wordlist : {args.wordlist}\n")

    # ------------------------------------------------------
    # Passive Recon
    # ------------------------------------------------------
    console.rule("[bold cyan]Passive Recon (crt.sh)[/bold cyan]")
    crt_results = crtsh_enum(domain)

    # ------------------------------------------------------
    # DNS Bruteforce
    # ------------------------------------------------------
    console.rule("[bold cyan]DNS Bruteforce[/bold cyan]")
    if args.use_async:
        words = load_wordlist(args.wordlist)
        dns_results = asyncio.run(dns_bruteforce_async(domain, words))
    else:
        dns_results = dns_bruteforce(domain, args.wordlist, threads)

    all_results = set(crt_results + dns_results)
    console.print(f"[green][+] Found {len(all_results)} subdomains[/green]\n")

    # ------------------------------------------------------
    # HTTP Probe
    # ------------------------------------------------------
    console.rule("[bold cyan]HTTP Probe[/bold cyan]")
    if args.no_http:
        alive_hosts = list(all_results)
    else:
        alive_hosts = (
            asyncio.run(probe_http_async(all_results))
            if args.use_async
            else probe_http(all_results)
        )

    console.print(f"[green][+] Alive hosts: {len(alive_hosts)}[/green]\n")

    # ------------------------------------------------------
    # Tech Detection
    # ------------------------------------------------------
    tech_results = {}
    if args.tech_detect:
        console.rule("[bold cyan]Technology Detection[/bold cyan]")
        for host in alive_hosts:
            techs = detect_tech(host)
            if techs:
                tech_results[host] = techs
                console.print(f"[+] {host}")
                for t in techs:
                    console.print(f"    • {t}")

    # ------------------------------------------------------
    # Save Subdomains
    # ------------------------------------------------------
    save_results(args.output, all_results)
    console.print(f"\n[green][+] Subdomains saved to {args.output}[/green]")

    # ------------------------------------------------------
    # Port Scanning
    # ------------------------------------------------------
    port_results = {}
    fingerprint_results = {}

    if args.scan_ports:
        console.rule("[bold red]Port Scanning[/bold red]")
        for host in alive_hosts:
            hostname = host.replace("http://", "").replace("https://", "")
            console.print(f"\n[bold]{hostname}[/bold]")

            if args.async_ports:
                open_ports = asyncio.run(scan_ports_async(hostname))
            else:

                open_ports = scan_host_ports(hostname, threads=threads)

            if open_ports:
                port_results[hostname] = open_ports
                for p in open_ports:
                    console.print(f"  [+] Port {p}")
                    if args.fingerprint:
                        svc = fingerprint_service(hostname, p)
                        fingerprint_results[(hostname, p)] = svc
                        console.print(f"      └─ {svc}")
            else:
                console.print("  [-] No open ports")

    # ------------------------------------------------------
    # Reports
    # ------------------------------------------------------
    if args.html_report:
        generate_html_report(domain, all_results, alive_hosts, port_results, args.html_report)
        console.print(f"\n[green][+] HTML report saved to {args.html_report}[/green]")

    if args.json:
        export_to_json(
            output_file=args.json,
            domain=domain,
            subdomains=all_results,
            alive_hosts=alive_hosts,
            port_results=port_results,
            fingerprint_results=fingerprint_results,
            tech_results=tech_results,
            version="1.1.0"
        )
        console.print(f"[green][+] JSON report saved to {args.json}[/green]")

    console.rule("[bold green]Scan Finished[/bold green]")
    console.print(f"Total subdomains found: {len(all_results)}")


if __name__ == "__main__":
    main()
