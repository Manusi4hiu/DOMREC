import requests

def crtsh_enum(domain):
    url = f"https://crt.sh/?q=%25.{domain}&output=json"
    headers = {
        "User-Agent": "Mozilla/5.0 (Recon Tool)"
    }

    subdomains = set()

    try:
        r = requests.get(url, headers=headers, timeout=15)

        if r.status_code != 200:
            return []

        if not r.text.startswith("["):
            return []

        data = r.json()

        for entry in data:
            names = entry.get("name_value", "")
            for sub in names.split("\n"):
                if domain in sub:
                    subdomains.add(sub.strip())

    except Exception as e:
        print(f"[!] crt.sh error: {e}")

    return list(subdomains)
