
# DOMREC

**DOMREC** is a domain reconnaissance and attack surface mapping tool written in Python.  
It combines passive and active reconnaissance techniques to help identify subdomains, web services, open ports, running services, and web technologies.

This tool is designed for **security testing, infrastructure auditing, and learning purposes**.

---

## ✨ Features

- Passive subdomain enumeration (crt.sh)
- DNS bruteforce (sync & async)
- HTTP probing (alive web detection)
- Port scanning (sync & async)
- Service fingerprinting
- Web technology detection (WhatWeb-like)
- HTML report generation
- JSON export
- Clean CLI output with progress indication

---

## 📦 Installation

### Option 1: Run from source (Python)

Requirements:
- Python **3.10+**
- pip

```
git clone https://github.com/<your-username>/domrec.git
cd domrec
pip install -r requirements.txt
````

Run:

```bash
python -m domrec.cli -d example.com
```

---

### Option 2: Standalone Binary (Recommended)

Precompiled binaries are available in **GitHub Releases**:

* Windows: `domrec.exe`
* Linux: `domrec`

No Python or virtual environment required.

```bash
./domrec -d example.com
```

---

## 🚀 Usage

Basic scan:

```bash
domrec -d example.com
```

Async DNS & HTTP scan:

```bash
domrec -d example.com --async
```

Port scanning:

```bash
domrec -d example.com --scan-ports
```

Async port scan + service fingerprinting:

```bash
domrec -d example.com --scan-ports --async-ports --fingerprint
```

Web technology detection:

```bash
domrec -d example.com --tech-detect
```

Full scan with report:

```bash
domrec -d example.com --async --scan-ports --fingerprint --tech-detect --html-report report.html
```

Export JSON:

```bash
domrec -d example.com --json result.json
```

---

## 🧰 CLI Options

```
-d, --domain           Target domain
-w, --wordlist         Custom subdomain wordlist
-t, --threads          Number of threads (default: 20)

--async                Async DNS & HTTP scan
--no-http              Skip HTTP probing

--scan-ports           Enable port scanning
--async-ports          Async port scanning
--fingerprint          Service fingerprinting
--tech-detect          Web technology detection

-o, --output           Save subdomains to file
--html-report          Generate HTML report
--json                 Export JSON report
```

---

## 📊 Output

DOMREC can generate:

* Plain text subdomain list
* Console scan output
* HTML report
* JSON structured report

---

## ⚠️ Disclaimer

This tool is intended **for educational purposes and authorized security testing only**.
The author is **not responsible** for misuse or illegal activities performed with this tool.

Always ensure you have **explicit permission** before scanning any target.

---

## 👨‍💻 Author

**manusi4hiu**

---