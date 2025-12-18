import requests

requests.packages.urllib3.disable_warnings()


TECH_SIGNATURES = {
    "WordPress": [
        "wp-content",
        "wp-includes"
    ],
    "Laravel": [
        "laravel_session",
        "XSRF-TOKEN"
    ],
    "Django": [
        "csrftoken",
        "django"
    ],
    "Flask": [
        "Werkzeug",
        "flask"
    ],
    "ASP.NET": [
        "ASP.NET",
        "X-Powered-By: ASP.NET"
    ],
    "PHP": [
        "PHPSESSID",
        "X-Powered-By: PHP"
    ],
    "nginx": [
        "nginx"
    ],
    "Apache": [
        "apache"
    ],
    "IIS": [
        "Microsoft-IIS"
    ]
}


def detect_tech(url, timeout=5):
    tech_found = set()

    try:
        r = requests.get(
            url,
            timeout=timeout,
            verify=False,
            allow_redirects=True,
            headers={"User-Agent": "domrec"}
        )
    except Exception:
        return []

    headers = "\n".join(
        [f"{k}: {v}" for k, v in r.headers.items()]
    ).lower()

    body = r.text.lower()
    cookies = ";".join(r.cookies.keys()).lower()

    combined = headers + body + cookies

    for tech, signs in TECH_SIGNATURES.items():
        for sign in signs:
            if sign.lower() in combined:
                tech_found.add(tech)

    return sorted(tech_found)
