import json
from datetime import datetime


def export_to_json(
    output_file,
    domain,
    subdomains,
    alive_hosts,
    port_results=None,
    fingerprint_results=None,
    tech_results=None,
    version="1.1.0"
):
    port_results = port_results or {}
    fingerprint_results = fingerprint_results or {}
    tech_results = tech_results or {}

    data = {
        "meta": {
            "tool": "domrec",
            "version": version,
            "generated_at": datetime.utcnow().isoformat() + "Z"
        },
        "target": domain,
        "summary": {
            "total_subdomains": len(subdomains),
            "total_alive_hosts": len(alive_hosts),
            "total_hosts_with_ports": len(port_results)
        },
        "subdomains": sorted(subdomains),
        "alive_hosts": sorted(alive_hosts),
        "ports": {}
    }

    for host, ports in port_results.items():
        data["ports"][host] = {}

        for p in ports:
            service = fingerprint_results.get((host, p))
            tech = tech_results.get(host)

            data["ports"][host][str(p)] = {
                "service": service or "unknown",
                "technology": tech or []
            }

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    return output_file
