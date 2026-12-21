"""Fetch Summer 2027 internships, keep the ones that fit, score them, and write docs/data/jobs.json.

Runs daily from GitHub Actions. Source: the public SimplifyJobs/Summer2027-Internships list.
Edit the settings below to change what gets kept.
"""
import datetime as dt
import json
import os
import re
import urllib.request

SOURCE_URL = "https://raw.githubusercontent.com/SimplifyJobs/Summer2027-Internships/dev/.github/scripts/listings.json"
TERM = "Summer 2027"
OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "data", "jobs.json")

CATEGORIES = {
    "Software": "Software", "Software Engineering": "Software",
    "Hardware": "Hardware", "Hardware Engineering": "Hardware",
    "AI/ML/Data": "AI/ML", "Data Science, AI & Machine Learning": "AI/ML",
}

NON_US = re.compile(
    r"canada|toronto|vancouver|montreal|ontario|\bON\b|\bBC\b|\bQC\b|\buk\b|london|india|germany|mexico|ireland|"
    r"israel|singapore|china|japan|poland|netherlands|france|spain|korea|taiwan|brazil|australia|switzerland|sweden|"
    r"romania|hungary|czech|philippines|vietnam|malaysia|costa rica|denmark|belgium|italy|scotland|austria|portugal|"
    r"argentina|colombia|chile|egypt|uae|dubai|hong kong|bangalore|bengaluru|hyderabad|pune|chennai|edinburgh|"
    r"amsterdam|berlin|munich|paris|dublin|tel aviv|shanghai|beijing|tokyo|seoul", re.I)
EXCLUDE_TITLE = re.compile(r"phd|ph\.d|doctoral|citizen|clearance|secret|undergrad|high school|\bmba\b", re.I)
DEFENSE = re.compile(
    r"anduril|caci|nightwing|johns hopkins applied|rtx|raytheon|draper|shield ai|aerovironment|lockheed|northrop|"
    r"general dynamics|l3harris|bae systems|leidos|saic|booz|mitre|sandia|lawrence livermore|los alamos|"
    r"national laboratory|boeing|huntington ingalls|peraton|parsons|textron|sierra nevada|palantir", re.I)
TEXAS = re.compile(r", TX\b|Texas|Austin|Dallas|Houston|San Antonio|Irving|Frisco|Plano", re.I)


def keep(x):
    if not (x.get("active") and x.get("is_visible")):
        return None
    cat = CATEGORIES.get(x.get("category"))
    if not cat:
        return None
    terms = x.get("terms") or []
    title = x.get("title", "")
    if TERM not in terms and not ("N/A" in terms and "2027" in title and re.search("summer", title, re.I)):
        return None
    degrees = x.get("degrees") or []
    if degrees and "Master's" not in degrees:
        return None
    if EXCLUDE_TITLE.search(title) or x.get("sponsorship") == "U.S. Citizenship is Required":
        return None
    locs = [l for l in (x.get("locations") or []) if not NON_US.search(l)]
    if not locs:
        return None
    return cat, locs


def score(title, cat, locs, posted):
    s = 0
    if re.search(r"embedded|firmware", title, re.I):
        s += 4
    if re.search(r"hardware applications|validation|verification|test|automation|systems", title, re.I):
        s += 2
    if re.search(r"software (engineer|developer|development)|full[- ]?stack|back[- ]?end|front[- ]?end|\.net|web|cloud|platform|application", title, re.I):
        s += 3
    if re.search(r"\bAI\b|machine learning|\bML\b|computer vision|perception", title, re.I):
        s += 2
    if re.search(r"\bRF\b|photonic|physicist|quantum|analog|circuit design|semiconductor device|mechanical|chemical|supply chain|packaging|layout", title, re.I):
        s -= 3
    if any(TEXAS.search(l) for l in locs):
        s += 1
    if (dt.date.today() - posted).days <= 30:
        s += 1
    return s


def main():
    src = os.environ.get("LISTINGS_FILE")
    if src:
        data = json.load(open(src))
    else:
        with urllib.request.urlopen(SOURCE_URL, timeout=60) as r:
            data = json.load(r)

    jobs, seen = [], set()
    for x in data:
        k = keep(x)
        if not k or x["url"] in seen:
            continue
        seen.add(x["url"])
        cat, locs = k
        posted = dt.date.fromtimestamp(x["date_posted"])
        title = x["title"]
        s = score(title, cat, locs, posted)
        hardware_lean = bool(re.search(r"embedded|firmware|hardware|validation|verification|FPGA|silicon", title, re.I)) or cat == "Hardware"
        notes = []
        if DEFENSE.search(x["company_name"]):
            s -= 3
            notes.append("Defense/gov: often requires U.S. citizenship")
        if x.get("sponsorship") == "Does Not Offer Sponsorship":
            notes.append("Says no sponsorship (CPT may still be OK)")
        jobs.append({
            "company": x["company_name"],
            "role": title,
            "type": cat,
            "locations": locs,
            "posted": posted.isoformat(),
            "url": x["url"],
            "score": s,
            "fit": "High" if s >= 4 else "Medium" if s >= 2 else "Low",
            "hardwarePick": hardware_lean and s >= 5 and not notes,
            "notes": "; ".join(notes),
        })

    jobs.sort(key=lambda j: (-j["score"], -dt.date.fromisoformat(j["posted"]).toordinal()))
    out = {"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"), "count": len(jobs), "jobs": jobs}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(out, f, indent=1)
    print(f"Wrote {len(jobs)} jobs")


if __name__ == "__main__":
    main()
