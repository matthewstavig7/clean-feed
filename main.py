import os
import re

def load_lines(filepath):
    if not os.path.exists(filepath):
        return set()
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        return {
            line.strip().lower()
            for line in f
            if line.strip() and not line.startswith("#") and not line.startswith("!")
        }

def write_file(filepath, lines):
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

def main():
    domains = sorted(load_lines("domains.txt"))
    searches = sorted(load_lines("searches.txt"))
    thirst = sorted(load_lines("thirst_terms.txt"))
    exceptions = sorted({"github.com"} | load_lines("exceptions.txt"))
    all_search_blocks = sorted(set(searches) | set(thirst))

    # --- OUTPUT 1: Pure DNS Blocklist for AdGuard Home ---
    dns_lines = [
        "! Title: Custom AdGuard Home Domain Blocklist",
        "! Expires: 12 hours",
        f"! Total Domains: {len(domains)}",
        "",
    ]
    for d in domains:
        dns_lines.append(f"||{d}^")
    write_file("dns_blocklist.txt", dns_lines)

    # --- OUTPUT 2: Pure Generic Universal Search Filter ---
    search_engines = "google.com,bing.com,duckduckgo.com,brave.com,yahoo.com,startpage.com,ecosia.org"
    generic_containers = ":is(article, li, figure, aside, div[data-id], div[data-ri], div[data-hveid])"

    browser_lines = [
        "! Title: Pure Generic Universal Search Filter",
        "! Expires: 12 hours",
        f"! Domains: {len(domains)} | Searches: {len(searches)} | Thirst Terms: {len(thirst)}",
        "",
        "! 1. Website Exceptions",
    ]
    for d in exceptions:
        browser_lines.append(f"@@||{d}^$document")
        browser_lines.append(f"@@||{d}^$elemhide")
    browser_lines.append("")

    # 2. Universal Search Query URL Blocks (catches ?q=, ?p=, ?query= across all engines)
    if all_search_blocks:
        browser_lines.append("! 2. Universal Search Query URL Blocks")
        for term in all_search_blocks:
            parts = term.split()
            if len(parts) > 1:
                for q in sorted({"+".join(parts), "%20".join(parts), "-".join(parts), "".join(parts)}):
                    browser_lines.append(f"*{q}*$document,subdocument,xmlhttprequest,other")
            elif len(term) >= 5:
                browser_lines.append(f"*{term}*$document,subdocument,xmlhttprequest,other")
        browser_lines.append("")

    # 3. Generic Semantic Container Hiding (Blocked Domains)
    if domains:
        browser_lines.append("! 3. Generic Container Hiding for Blocked Domains")
        for d in domains:
            root_name = d.split(".")[0]
            escaped_d = re.escape(d)
            if len(root_name) >= 5:
                browser_lines.append(
                    f'{search_engines}##{generic_containers}:has(a[href*="{d}" i], [data-href*="{d}" i], a[aria-label*="{root_name}" i], img[alt*="{root_name}" i])'
                )
            else:
                browser_lines.append(
                    f'{search_engines}##{generic_containers}:has(a[href*="{d}" i], [data-href*="{d}" i])'
                )
            browser_lines.append(f"{search_engines}##{generic_containers}:has-text(/{escaped_d}/i)")
        browser_lines.append("")

    # 4. Generic Semantic Container Hiding (Blocked Searches & Thirst Terms)
    if all_search_blocks:
        browser_lines.append("! 4. Generic Container Hiding for Blocked Searches & Thirst Terms")
        for term in all_search_blocks:
            parts = term.split()
            if len(parts) > 1:
                spaced_slug = "-".join(parts)
                under_slug = "_".join(parts)
                joined = "".join(parts)
                escaped_term = re.escape(term)
                browser_lines.append(
                    f'{search_engines}##{generic_containers}:has(a[href*="{spaced_slug}" i], a[href*="{under_slug}" i], a[href*="{joined}" i], img[alt*="{term}" i])'
                )
                browser_lines.append(f"{search_engines}##{generic_containers}:has-text(/{escaped_term}/i)")
            elif len(term) >= 5:
                escaped_term = re.escape(term)
                browser_lines.append(
                    f'{search_engines}##{generic_containers}:has(a[href*="{term}" i], img[alt*="{term}" i])'
                )
                browser_lines.append(f"{search_engines}##{generic_containers}:has-text(/{escaped_term}/i)")

    write_file("filters.txt", browser_lines)

if __name__ == "__main__":
    main()
