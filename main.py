import os
from datetime import datetime, timezone
from universal_search import build_patterns, generate_universal_search
# from specific_search_engines import generate_specific_search_engines

BASE_VERSION = "v1.07"

def get_version():
    run_num = os.getenv("GITHUB_RUN_NUMBER")
    if run_num:
        return f"{BASE_VERSION}.{run_num}"
    return f"{BASE_VERSION}-local"

DEFAULT_ENGINES = [
    "google.com",
    "bing.com",
    "duckduckgo.com",
    "brave.com",
    "yahoo.com",
    "startpage.com",
    "ecosia.org",
]

def load_lines(filepath):
    if not os.path.exists(filepath):
        return set()
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        return {
            line.strip().lower()
            for line in f
            if line.strip() and not line.startswith("#") and not line.startswith("!")
        }

def load_ordered_lines(filepath, fallback):
    if not os.path.exists(filepath):
        return list(fallback)
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        lines = [
            line.strip().lower()
            for line in f
            if line.strip() and not line.startswith("#") and not line.startswith("!")
        ]
    seen = set()
    ordered = [x for x in lines if not (x in seen or seen.add(x))]
    return ordered if ordered else list(fallback)

def write_file(filepath, lines):
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

def main():
    version = get_version()
    engines = load_ordered_lines("engines.txt", DEFAULT_ENGINES)
    exceptions = sorted({"github.com"} | load_lines("exceptions.txt"))
    domains = sorted(load_lines("domains.txt") - set(exceptions))
    searches = sorted(load_lines("searches.txt"))
    thirst = sorted(load_lines("thirst_terms.txt"))
    built_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    domain_roots = {d.split(".")[0] for d in domains if len(d.split(".")[0]) >= 5}
    all_search_blocks = sorted(
        term for term in (set(searches) | set(thirst))
        if term not in domain_roots
    )

    # --- OUTPUT 1: Pure DNS Blocklist for AdGuard Home ---
    dns_lines = [
        f"! Title: Custom AdGuard Home Domain Blocklist ({version})",
        f"! Version: {version} (Built: {built_at})",
        "! Expires: 12 hours",
        f"! Total Domains: {len(domains)}",
        "",
        *(f"||{d}^" for d in domains),
    ]
    write_file("dns_blocklist.txt", dns_lines)

    # --- OUTPUT 2: Browser Cosmetic Filter (Part A Only — Isolation Test) ---
    attr_selectors, text_patterns = build_patterns(domains, all_search_blocks)

    browser_lines = [
        f"! Title: Universal Content & Search Filter ({version})",
        f"! Version: {version} (Built: {built_at})",
        "! Expires: 12 hours",
        f"! Engines: {len(engines)} | Domains: {len(domains)} | Searches: {len(searches)} | Thirst Terms: {len(thirst)}",
        "",
        *generate_universal_search(engines, exceptions, attr_selectors, text_patterns),
        # *generate_specific_search_engines(engines, attr_selectors, text_patterns),
    ]
    write_file("filters.txt", browser_lines)

if __name__ == "__main__":
    main()
