import requests

def probe_http(subdomains):
    alive = []

    for sub in subdomains:
        for scheme in ["http", "https"]:
            url = f"{scheme}://{sub}"
            try:
                r = requests.get(url, timeout=5, allow_redirects=True)
                print(f"[LIVE] {url} -> {r.status_code}")
                alive.append(url)
                break
            except:
                pass

    return alive
