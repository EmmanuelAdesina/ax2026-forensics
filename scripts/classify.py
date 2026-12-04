"""League/category classifier using Polymarket slug prefixes first."""

PREFIX = {
    "nfl": "NFL", "nba": "NBA", "nhl": "NHL", "mlb": "MLB",
    "cfb": "College Football", "ncaab": "College Basketball", "ncaaf": "College Football",
    "ucl": "Soccer", "epl": "Soccer", "laliga": "Soccer", "seriea": "Soccer",
    "bundesliga": "Soccer", "ligue1": "Soccer", "ligue": "Soccer", "mls": "Soccer",
    "eredivisie": "Soccer", "primeira": "Soccer", "superlig": "Soccer", "copa": "Soccer",
    "libertadores": "Soccer", "cdr": "Soccer", "fif": "Soccer", "efa": "Soccer",
    "nlc": "Soccer", "elc": "Soccer", "sea": "Soccer", "j1": "Soccer", "k1": "Soccer",
    "atp": "Tennis", "wta": "Tennis",
    "cs2": "Esports-CS2", "dota2": "Esports-Dota", "lol": "Esports-LoL",
    "valorant": "Esports-Valorant",
    "ufc": "UFC/Boxing", "boxing": "UFC/Boxing",
    "f1": "F1", "cricket": "Cricket",
}


def classify(title: str, slug: str, event: str) -> str:
    for candidate in (slug or "", event or ""):
        prefix = candidate.lower().split("-")[0]
        if prefix in PREFIX:
            return PREFIX[prefix]
    text = f"{title} {slug} {event}".lower()
    if any(k in text for k in ("counter-strike", "cs2", "csgo")):
        return "Esports-CS2"
    if any(k in text for k in ("dota 2", "dota2")):
        return "Esports-Dota"
    if any(k in text for k in ("league of legends", "valorant")):
        return "Esports-LoL" if "league" in text else "Esports-Valorant"
    if any(k in text for k in ("bitcoin", "ethereum", "solana", "crypto", "xrp")):
        return "Crypto"
    if any(k in text for k in ("election", "president", "senate", "congress", "trump", "parliament")):
        return "Politics"
    if " vs. " in text or " fc " in text or "calcio" in text:
        return "Soccer"
    return "Other"
