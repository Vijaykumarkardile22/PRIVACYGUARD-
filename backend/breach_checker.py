"""Consent-based email breach lookup using the XposedOrNot public API.

Only call this function after the user has explicitly consented to sending
that email address to the provider. Do not pass passwords or other secrets.
"""

from urllib.parse import quote

import requests

API_BASE = "https://api.xposedornot.com/v1/check-email/"
USER_AGENT = "PrivacyGuard-MCA-Project/1.0"


def _flatten_breach_names(value):
    """Convert the provider's nested breach list into unique display names."""
    found = []

    def visit(item):
        if isinstance(item, str):
            name = item.strip()
            if name and name not in found:
                found.append(name)
        elif isinstance(item, list):
            for child in item:
                visit(child)
        elif isinstance(item, dict):
            # Some detailed responses may wrap names in objects.
            for key in ("name", "breach", "title"):
                if isinstance(item.get(key), str):
                    visit(item[key])

    visit(value)
    return found


def check_email_breaches(email):
    """Return found, not_found, rate_limited, or error with breach names."""
    clean_email = (email or "").strip().lower()
    if not clean_email or clean_email.count("@") != 1:
        return {
            "status": "error",
            "breaches": [],
            "message": "A valid email address is required for the breach lookup.",
        }

    url = API_BASE + quote(clean_email, safe="")
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json"}

    try:
        response = requests.get(url, headers=headers, timeout=15)
    except requests.exceptions.Timeout:
        return {
            "status": "error",
            "breaches": [],
            "message": "The breach provider did not respond before the timeout. Try again later.",
        }
    except requests.exceptions.RequestException as exc:
        return {
            "status": "error",
            "breaches": [],
            "message": "Could not contact the breach provider. Check your internet connection. Details: " + str(exc),
        }

    if response.status_code == 404:
        return {
            "status": "not_found",
            "breaches": [],
            "message": "No matching email record was returned by the provider.",
        }

    if response.status_code == 429:
        return {
            "status": "rate_limited",
            "breaches": [],
            "message": "The provider rate limit was reached. Wait before making another request.",
        }

    if response.status_code != 200:
        return {
            "status": "error",
            "breaches": [],
            "message": "The provider returned HTTP " + str(response.status_code) + ". Try again later.",
        }

    try:
        payload = response.json()
    except ValueError:
        return {
            "status": "error",
            "breaches": [],
            "message": "The provider returned an unreadable response.",
        }

    if isinstance(payload, dict) and str(payload.get("Error", "")).lower() == "not found":
        return {
            "status": "not_found",
            "breaches": [],
            "message": "No matching email record was returned by the provider.",
        }

    breach_names = _flatten_breach_names(payload.get("breaches", [])) if isinstance(payload, dict) else []

    if breach_names:
        return {
            "status": "found",
            "breaches": breach_names,
            "message": "The provider returned one or more matching breach records.",
        }

    return {
        "status": "not_found",
        "breaches": [],
        "message": "The provider returned no matching breach records.",
    }
