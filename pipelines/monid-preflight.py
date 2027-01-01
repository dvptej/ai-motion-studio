#!/usr/bin/env python3
"""Optional Monid integration. Read-only discovery, inspection, wallet and run polling.
No paid execution is available through this preflight adapter.
"""
import argparse
import json
import os
import re
import sys
from decimal import Decimal, InvalidOperation
from urllib.request import Request, urlopen, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError

BASE = "https://api.monid.ai"
CAP = Decimal("1.00")
RESERVE = Decimal("0.15")

class Blocked(ValueError):
    pass

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def usd(value):
    if isinstance(value, bool):
        raise Blocked("invalid monetary value")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise Blocked("invalid monetary value")
    if not result.is_finite() or result < 0:
        raise Blocked("invalid monetary value")
    return result

def plan(balance, jobs, promo_only=False):
    """Offline estimate, not authorization; never sends scene assets."""
    available = min(usd(balance), CAP)
    total = Decimal("0")
    for job in jobs:
        count = job.get("count")
        if type(count) is not int or not 1 <= count <= 4:
            raise Blocked("invalid clip count")
        total += usd(job["estimated_usd_per_clip"]) * count
    if not jobs:
        raise Blocked("empty benchmark")
    return {"estimated_usd": str(total), "reserve_usd": str(RESERVE),
            "wallet_usd": str(available), "within_estimate": total + RESERVE <= available,
            "promo_only_attested": promo_only, "execution_authorized": False,
            "status": "PREFLIGHT_ONLY"}

def request(path, body=None):
    if path not in ("/v1/wallet/balance", "/v1/discover", "/v1/inspect") and not re.fullmatch(r"/v1/runs/[A-Za-z0-9_-]+", path):
        raise Blocked("endpoint not permitted by read-only adapter")
    if (path in ("/v1/discover", "/v1/inspect")) != (body is not None):
        raise Blocked("unexpected request method")
    token = os.environ.get("MONID_API_KEY")
    if not token:
        raise Blocked("MONID_API_KEY is not configured")
    req = Request(BASE + path, data=None if body is None else json.dumps(body).encode(),
                  headers={"Authorization": "Bearer " + token, "Content-Type": "application/json"})
    try:
        with build_opener(NoRedirect()).open(req, timeout=40) as response:
            return json.load(response)
    except (HTTPError, URLError, TimeoutError, ValueError) as exc:
        raise Blocked("Monid request failed; inspect account/network locally") from None

def classify_inspect(data):
    price = data.get("price") or {}
    try:
        amount = usd(price.get("amount"))
    except Blocked:
        amount = None
    # Catalog pricing alone does not prove a hard maximum or promotional funding.
    fixed_candidate = (price.get("type") == "PER_CALL" and price.get("currency") == "USD"
                       and amount is not None and amount > 0
                       and not data.get("byok") and not price.get("notes")
                       and not price.get("flatFee") and not price.get("tiers"))
    return {"fixed_price_candidate": fixed_candidate, "execution_authorized": False,
            "requires": ["confirm current endpoint schema and hard upper charge",
                         "confirm promo-only isolated workspace and no BYOK",
                         "verify provider rights and input retention",
                         "review server-side budget; do not rely on maxCost alone"]}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("balance")
    discover = sub.add_parser("discover")
    discover.add_argument("query")
    inspect = sub.add_parser("inspect")
    inspect.add_argument("provider")
    inspect.add_argument("endpoint")
    poll = sub.add_parser("poll")
    poll.add_argument("run_id")
    budget = sub.add_parser("plan")
    budget.add_argument("manifest")
    budget.add_argument("--balance", required=True)
    budget.add_argument("--promo-only-attested", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "balance":
            result = request("/v1/wallet/balance")
        elif args.command == "discover":
            result = request("/v1/discover", {"query": args.query})
        elif args.command == "inspect":
            result = request("/v1/inspect", {"provider": args.provider, "endpoint": args.endpoint})
            result = {"endpoint": result, "qualification": classify_inspect(result)}
        elif args.command == "poll":
            result = request("/v1/runs/" + args.run_id)
        else:
            with open(args.manifest, encoding="utf-8") as handle:
                result = plan(args.balance, json.load(handle)["jobs"], args.promo_only_attested)
        print(json.dumps(result, indent=2))
    except (Blocked, KeyError, TypeError, OSError, ValueError) as exc:
        print("BLOCKED: check credentials, manifest and pricing; no execution attempted", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
