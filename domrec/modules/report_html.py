from datetime import datetime
from html import escape


def generate_html_report(
    domain,
    subdomains,
    alive_hosts=None,
    port_results=None,
    output_file="report.html"
):
    alive_hosts = alive_hosts or []
    port_results = port_results or {}

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>DomRec Report - {domain}</title>
<style>
body {{
    font-family: Arial, sans-serif;
    background: #0f172a;
    color: #e5e7eb;
    padding: 20px;
}}
h1, h2 {{
    color: #38bdf8;
}}
.section {{
    background: #020617;
    padding: 15px;
    margin-bottom: 20px;
    border-radius: 8px;
}}
ul {{
    list-style: none;
    padding-left: 0;
}}
li {{
    padding: 4px 0;
}}
.badge {{
    background: #22c55e;
    color: #020617;
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 12px;
}}
.port {{
    color: #fbbf24;
}}
</style>
</head>
<body>

<h1>DomRec Recon Report</h1>

<div class="section">
<strong>Target:</strong> {escape(domain)}<br>
<strong>Scan Time:</strong> {now}<br>
<strong>Total Subdomains:</strong> {len(subdomains)}
</div>

<div class="section">
<h2>📌 Subdomains</h2>
<ul>
{"".join(f"<li>{escape(s)}</li>" for s in sorted(subdomains))}
</ul>
</div>

<div class="section">
<h2>🌐 Alive Web Hosts</h2>
<ul>
{"".join(f"<li><span class='badge'>LIVE</span> {escape(h)}</li>" for h in alive_hosts)}
</ul>
</div>

<div class="section">
<h2>🔓 Open Ports</h2>
<ul>
{"".join(
    f"<li>{escape(host)} : " +
    ", ".join(f"<span class='port'>{p}</span>" for p in ports) +
    "</li>"
    for host, ports in port_results.items()
)}
</ul>
</div>

</body>
</html>
"""

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html)

    return output_file
