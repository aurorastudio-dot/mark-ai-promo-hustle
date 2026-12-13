#!/usr/bin/env python3
"""Deterministic scoring for the mark-ai-promo-hustle skill.

  score_leads.py niches niches.json            > niches_ranked.csv
  score_leads.py leads raw.jsonl --stage pre   --out pre.csv
  score_leads.py leads enriched.jsonl --per-niche 40 --out hit_list.csv --rejected rejected.csv
  score_leads.py selftest
"""
import argparse, csv, datetime as dt, json, math, re, sys, unicodedata
from collections import Counter
from urllib.parse import urlparse

TODAY = dt.date.today()
BUILDERS = r"wix|squarespace|shopify|wordpress|godaddy|webflow|weebly|jimdo|strikingly|duda|square|hostinger|ionos|carrd|framer|google"
AGENCY_RE = re.compile(r"\b(website|site|web design|designed|developed|built|marketing|managed|seo|created)\s+(by|:)\s*([^\n|]{2,40})", re.I)
LOCATOR_RE = re.compile(r"/(locations?|store-?locator|stores|find-a-store|our-locations|branches|franchis\w*)(/|$|\?)", re.I)
IMG_SKIP_RE = re.compile(r"\.svg|logo|icon|favicon|sprite|pixel|avatar|badge|placeholder|spinner|payment|flag", re.I)
VIDEO_RE = re.compile(r"youtube\.com|youtu\.be|vimeo\.com|tiktok\.com/@[^/]+/video|\.mp4|\.webm|\.mov", re.I)


# ---------- helpers ----------
def norm_name(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = re.split(r"\s[-|–]\s|\(", s)[0]
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def domain(url):
    if not url:
        return ""
    if "://" not in url:
        url = "http://" + url
    d = urlparse(url).netloc.lower()
    return d[4:] if d.startswith("www.") else d


def urls(items):
    out = []
    for x in items or []:
        if isinstance(x, dict):
            x = x.get("url") or x.get("href") or x.get("src") or ""
        if isinstance(x, str) and x:
            out.append(x)
    return out


def socials(links):
    found = {}
    for u in links:
        lu = u.lower()
        for key, pat in (("instagram", "instagram.com/"), ("facebook", "facebook.com/"), ("tiktok", "tiktok.com/@"),
                         ("linkedin", "linkedin.com/"), ("whatsapp", "wa.me/"), ("whatsapp", "api.whatsapp.com"),
                         ("youtube", "youtube.com/")):
            if pat in lu and key not in found and not re.search(r"/(sharer|share|intent|plugins|dialog)", lu):
                found[key] = u
    return found


def emails(links):
    out = []
    for u in links:
        if u.lower().startswith("mailto:"):
            e = u[7:].split("?")[0].strip()
            if "@" in e and e not in out:
                out.append(e)
    # generic inbox first (info@, hello@ ...)
    return sorted(out, key=lambda e: 0 if re.match(r"(info|hello|contact|enquiries|office|team|mail|bookings?)@", e, re.I) else 1)


def month_date(m):
    try:
        return dt.date(int(str(m)[:4]), int(str(m)[5:7]), 1)
    except Exception:
        return None


def momentum(months):
    rows = [(month_date(m.get("month")), m) for m in months or []]
    rows = [(d, m) for d, m in rows if d]
    if not rows:
        return {"momentum": False, "recent_review": False, "owner_rate": 0.0}
    cutoff3 = (TODAY.replace(day=1) - dt.timedelta(days=62)).replace(day=1)   # current + 2 previous months
    cutoff60 = TODAY - dt.timedelta(days=60)
    recent = [m.get("review_count") or 0 for d, m in rows if d >= cutoff3]
    earlier = [m.get("review_count") or 0 for d, m in rows if d < cutoff3]
    rec_avg = sum(recent) / 3 if recent else 0
    earl_avg = sum(earlier) / len(earlier) if earlier else 0
    total = sum(m.get("review_count") or 0 for _, m in rows)
    owner = sum(m.get("owner_responses") or 0 for _, m in rows)
    return {
        "momentum": bool(earlier) and earl_avg > 0 and rec_avg >= 1.2 * earl_avg,
        "recent_review": any((m.get("review_count") or 0) > 0 and d >= cutoff60.replace(day=1) for d, m in rows),
        "owner_rate": owner / total if total else 0.0,
    }


# ---------- leads ----------
def hard_filter(r, args, name_counts, dom_counts, contacted, stage):
    status = r.get("business_status")
    if status and status != "operational":
        return f"status {status}"
    rating = r.get("rating")
    if rating is None or rating < args.min_rating:
        return f"rating {rating}"
    rc = r.get("review_count")
    if rc is None or not (args.min_reviews <= rc <= args.max_reviews):
        return f"reviews {rc}"
    nn, dom = norm_name(r.get("name")), domain(real_site(r))
    if name_counts[nn] >= args.chain_min or (dom and dom_counts[dom] >= args.chain_min):
        return "chain (repeated name/domain)"
    if r.get("feature_id") in contacted or (dom and dom in contacted):
        return "already contacted"
    links = urls(r.get("site_links"))
    if stage == "full":
        if any(LOCATOR_RE.search(u) for u in links if domain(u) == dom):
            return "chain (store locator)"
        m = AGENCY_RE.search(r.get("site_tail") or "")
        if m and not re.search(BUILDERS, m.group(3), re.I):
            return f"agency credit: {m.group(0).strip()[:60]}"
    if not (r.get("website") or r.get("phone") or r.get("phone_e164") or emails(links) or socials(links)):
        return "no contact channel"
    return None


def real_site(r):
    """Maps sometimes lists an Instagram/Facebook page as the website."""
    w = r.get("website") or ""
    return "" if socials([w]) or "linktr.ee" in w else w


def photo_count(images):
    # same photo is served at many widths: count unique paths, skip inline data and logos
    return len({u.split("?")[0] for u in urls(images) if not u.startswith("data:") and not IMG_SKIP_RE.search(u.split("?")[0])})


def score_lead(r):
    links = urls(r.get("site_links")) + ([r["website"]] if r.get("website") else [])
    imgs = urls(r.get("site_images"))
    soc = socials(links)
    mom = momentum(r.get("trend_months"))
    s, gap = 0, []
    has_site = bool(real_site(r)) and not r.get("site_error")
    if not real_site(r):
        s += 30; gap.append("no website" + (" (social page only)" if r.get("website") else ""))
    elif has_site:
        n = photo_count(imgs)
        if n < 5:
            s += 25; gap.append(f"only {n} photos on site")
        elif n <= 12:
            s += 10; gap.append(f"{n} photos on site")
        if not any(VIDEO_RE.search(u) for u in links + imgs):
            s += 15; gap.append("no video")
    if not soc:
        s += 15; gap.append("no social links")
    elif "instagram" not in soc:
        s += 10; gap.append("no Instagram linked")
    if mom["momentum"]:
        s += 15
    if mom["recent_review"]:
        s += 5
    if mom["owner_rate"] >= 0.3:
        s += 10
    if (r.get("rating") or 0) >= 4.6:
        s += 10
    return min(s, 100), ", ".join(gap) or "visuals ok, strong reviews", soc, emails(links), mom


def best_channel(r, soc, ems):
    for key, ok in (("email", ems), ("instagram", soc.get("instagram")), ("facebook", soc.get("facebook")),
                    ("whatsapp", soc.get("whatsapp")), ("contact form", real_site(r)),
                    ("linkedin", soc.get("linkedin")), ("phone", r.get("phone") or r.get("phone_e164"))):
        if ok:
            return key
    return ""


def load_contacted(path):
    out = set()
    if path:
        try:
            with open(path, newline="") as f:
                for row in csv.DictReader(f):
                    out.update(x for x in (row.get("feature_id"), row.get("domain")) if x)
        except FileNotFoundError:
            pass
    return out


def run_leads(args):
    rows, seen = [], set()
    with open(args.input) as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                k = r.get("feature_id") or (r.get("name"), r.get("address"))
                if k not in seen:
                    seen.add(k); rows.append(r)
    name_counts = Counter(norm_name(r.get("name")) for r in rows)
    dom_counts = Counter(d for d in (domain(real_site(r)) for r in rows) if d)
    contacted = load_contacted(args.contacted)
    keep, rej = [], []
    for r in rows:
        why = hard_filter(r, args, name_counts, dom_counts, contacted, args.stage)
        (rej.append((r, why)) if why else keep.append(r))

    out = open(args.out, "w", newline="") if args.out else sys.stdout
    w = csv.writer(out)
    if args.stage == "pre":
        keep.sort(key=lambda r: (r.get("niche", ""), -(r.get("review_count") or 0)))
        w.writerow(["niche", "name", "feature_id", "website", "rating", "review_count", "maps_url"])
        for r in keep:
            w.writerow([r.get("niche", ""), r.get("name"), r.get("feature_id"), r.get("website", ""),
                        r.get("rating"), r.get("review_count"), r.get("maps_url", "")])
    else:
        scored = []
        for r in keep:
            s, gap, soc, ems, mom = score_lead(r)
            scored.append((r, s, gap, soc, ems, mom))
        scored.sort(key=lambda x: (x[0].get("niche", ""), -x[1], -(x[0].get("rating") or 0)))
        per = Counter()
        head = open_template_header()
        w.writerow(head)
        rank = 0
        for r, s, gap, soc, ems, mom in scored:
            n = r.get("niche", "")
            if per[n] >= args.per_niche:
                continue
            per[n] += 1; rank += 1
            ev = (f"firecrawl-maps {TODAY}: rating {r.get('rating')} ({r.get('review_count')} reviews); "
                  f"momentum {'up' if mom['momentum'] else 'flat'}; owner replies {mom['owner_rate']:.0%}")
            vals = {"rank": rank, "niche": n, "score": s, "visual_gap": gap, "name": r.get("name"),
                    "area": r.get("area") or r.get("address", ""), "rating": r.get("rating"),
                    "review_count": r.get("review_count"), "website": r.get("website", ""),
                    "email": ems[0] if ems else "", "instagram": soc.get("instagram", ""),
                    "facebook": soc.get("facebook", ""), "whatsapp": soc.get("whatsapp", ""),
                    "linkedin": soc.get("linkedin", ""), "phone": r.get("phone") or r.get("phone_e164") or "",
                    "maps_url": r.get("maps_url", ""), "feature_id": r.get("feature_id", ""),
                    "best_channel": best_channel(r, soc, ems), "status": "new", "evidence": ev}
            w.writerow([vals.get(h, "") for h in head])
    if args.rejected:
        with open(args.rejected, "w", newline="") as f:
            rw = csv.writer(f)
            rw.writerow(["niche", "name", "feature_id", "reason"])
            for r, why in rej:
                rw.writerow([r.get("niche", ""), r.get("name"), r.get("feature_id"), why])
    print(f"kept {len(keep)} / rejected {len(rej)} of {len(rows)}", file=sys.stderr)
    return keep, rej


def open_template_header():
    import os
    p = os.path.join(os.path.dirname(__file__), "..", "templates", "hit-list.csv")
    with open(p, newline="") as f:
        return next(csv.reader(f))


# ---------- niches ----------
def run_niches(path, out=sys.stdout):
    data = json.load(open(path))

    def norm(vals):
        lo, hi = min(vals), max(vals)
        return [0.5 if hi == lo else (v - lo) / (hi - lo) for v in vals]

    def col(k, f=lambda v: v):
        return norm([f(d.get(k) or 0) for d in data])

    sup = col("independent_count", lambda v: math.log1p(v))
    tr = col("trend_ratio")
    rc = col("rising_count")
    rs = col("rising_strength", lambda v: math.log1p(v))
    vis = col("visual_word_rate")
    web = col("website_share")
    for i, d in enumerate(data):
        d["score"] = round(25 * sup[i] + 20 * tr[i] + 15 * (0.6 * rc[i] + 0.4 * rs[i]) + 20 * vis[i] + 20 * web[i], 1)
    data.sort(key=lambda d: -d["score"])
    w = csv.writer(out)
    keys = ["category", "score", "independent_count", "trend_ratio", "rising_count", "rising_strength",
            "visual_word_rate", "website_share", "evidence"]
    w.writerow(["rank"] + keys)
    for i, d in enumerate(data, 1):
        w.writerow([i] + [(" | ".join(d[k]) if isinstance(d.get(k), list) else d.get(k, "")) for k in keys])
    return data


# ---------- self-check ----------
def selftest():
    import io, os, tempfile
    m = lambda months_ago, n, o=0: {"month": (TODAY.replace(day=1) - dt.timedelta(days=31 * months_ago)).strftime("%Y-%m"),
                                    "review_count": n, "owner_responses": o}
    recs = [
        {"niche": "bakery", "name": "Good Bakes", "feature_id": "0x1:0x1", "rating": 4.8, "review_count": 120,
         "business_status": "operational", "website": "goodbakes.co.uk",
         "site_links": ["https://instagram.com/goodbakes", "mailto:info@goodbakes.co.uk"],
         "site_images": ["https://goodbakes.co.uk/logo.png", "https://goodbakes.co.uk/a.jpg"],
         "site_tail": "© 2026 Good Bakes. Powered by Wix", "trend_months": [m(0, 6, 3), m(1, 5, 2), m(4, 2, 0), m(5, 2, 1)]},
        {"niche": "bakery", "name": "Chain Co - Leeds", "feature_id": "0x2:0x2", "rating": 4.5, "review_count": 200,
         "business_status": "operational", "website": "chainco.com"},
        {"niche": "bakery", "name": "Chain Co - York", "feature_id": "0x3:0x3", "rating": 4.5, "review_count": 200,
         "business_status": "operational", "website": "chainco.com"},
        {"niche": "bakery", "name": "Chain Co (Hull)", "feature_id": "0x4:0x4", "rating": 4.5, "review_count": 200,
         "business_status": "operational", "website": "chainco.com"},
        {"niche": "bakery", "name": "Low Rated", "feature_id": "0x5:0x5", "rating": 3.9, "review_count": 50,
         "business_status": "operational", "website": "low.com"},
        {"niche": "bakery", "name": "Agency Site", "feature_id": "0x6:0x6", "rating": 4.7, "review_count": 90,
         "business_status": "operational", "website": "agencysite.com", "site_tail": "Website by Pixel Media Ltd"},
        {"niche": "bakery", "name": "Closed Place", "feature_id": "0x7:0x7", "rating": 4.9, "review_count": 90,
         "business_status": "permanently_closed", "website": "closed.com"},
        {"niche": "bakery", "name": "No Site", "feature_id": "0x8:0x8", "rating": 4.4, "review_count": 30,
         "business_status": "operational", "phone": "01234 567890"},
    ]
    d = tempfile.mkdtemp()
    p = os.path.join(d, "e.jsonl")
    open(p, "w").write("\n".join(json.dumps(r) for r in recs))
    ns = argparse.Namespace(input=p, stage="full", contacted=None, per_niche=40, min_rating=4.2, min_reviews=15,
                            max_reviews=800, chain_min=3, out=os.path.join(d, "h.csv"), rejected=os.path.join(d, "r.csv"))
    keep, rej = run_leads(ns)
    names = {r["name"] for r in keep}
    assert names == {"Good Bakes", "No Site"}, names
    reasons = {r["name"]: why for r, why in rej}
    assert reasons["Chain Co - Leeds"].startswith("chain"), reasons
    assert reasons["Low Rated"].startswith("rating"), reasons
    assert reasons["Agency Site"].startswith("agency"), reasons
    assert reasons["Closed Place"].startswith("status"), reasons
    s, gap, soc, ems, mom = score_lead(recs[0])
    # 1 real photo (+25), no video (+15), IG present, momentum (+15), recent (+5), owner 6/15 (+10), rating 4.8 (+10)
    assert s == 80 and "only 1 photos" in gap and ems == ["info@goodbakes.co.uk"] and mom["momentum"], (s, gap, ems, mom)
    s2, gap2, *_ = score_lead(recs[7])
    assert s2 == 45 and "no website" in gap2, (s2, gap2)   # no site 30 + no social 15
    rows = list(csv.DictReader(open(ns.out)))
    assert rows[0]["name"] == "Good Bakes" and rows[0]["best_channel"] == "email", rows[0]
    # contacted ledger blocks repeats
    open(os.path.join(d, "c.csv"), "w").write("feature_id,domain,name,date,run\n0x1:0x1,,Good Bakes,,\n")
    ns.contacted = os.path.join(d, "c.csv")
    keep, _ = run_leads(ns)
    assert {r["name"] for r in keep} == {"No Site"}
    # Maps "website" that is really an Instagram page; width-variant duplicate photos; store locator = chain
    ig = {"name": "Crow Bakehouse", "rating": 4.8, "review_count": 17, "business_status": "operational",
          "website": "https://www.instagram.com/crow.bakehouse?igsh=x"}
    s3, gap3, soc3, *_ = score_lead(ig)
    assert "social page only" in gap3 and "instagram" in soc3 and s3 == 40, (s3, gap3)   # 30 + rating 10
    assert photo_count(["https://x.com/a.jpg?width=180", "https://x.com/a.jpg?width=900", "data:image/gif;base64,R0",
                        "https://x.com/logo.png?v=1", "https://x.com/b.jpg"]) == 2
    chain = {"niche": "bakery", "name": "The Cornish Bakery", "feature_id": "0x9:0x9", "rating": 4.5, "review_count": 423,
             "business_status": "operational", "website": "https://www.thecornishbakery.com/",
             "site_links": ["https://thecornishbakery.com/pages/locations"]}
    open(p, "w").write(json.dumps(chain))
    ns.contacted = None
    keep, rej = run_leads(ns)
    assert not keep and rej[0][1] == "chain (store locator)", rej
    nj = os.path.join(d, "n.json")
    json.dump([{"category": "a", "independent_count": 50, "trend_ratio": 1.3, "rising_count": 4, "rising_strength": 300,
                "visual_word_rate": .4, "website_share": .8},
               {"category": "b", "independent_count": 5, "trend_ratio": .8, "rising_count": 0, "rising_strength": 0,
                "visual_word_rate": .1, "website_share": .3}], open(nj, "w"))
    ranked = run_niches(nj, io.StringIO())
    assert ranked[0]["category"] == "a" and ranked[0]["score"] == 100.0 and ranked[1]["score"] == 0.0
    print("selftest ok")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("niches"); n.add_argument("input")
    l = sub.add_parser("leads"); l.add_argument("input")
    l.add_argument("--stage", choices=["pre", "full"], default="full")
    l.add_argument("--contacted"); l.add_argument("--per-niche", type=int, default=40)
    l.add_argument("--min-rating", type=float, default=4.2)
    l.add_argument("--min-reviews", type=int, default=15); l.add_argument("--max-reviews", type=int, default=800)
    l.add_argument("--chain-min", type=int, default=3)
    l.add_argument("--out"); l.add_argument("--rejected")
    sub.add_parser("selftest")
    a = ap.parse_args()
    if a.cmd == "niches":
        run_niches(a.input)
    elif a.cmd == "leads":
        run_leads(a)
    else:
        selftest()


if __name__ == "__main__":
    main()
