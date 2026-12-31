import os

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

    # --- OUTPUT 1: Pure DNS Blocklist for AdGuard Home ---
    dns_lines = [
        "! Title: Custom AdGuard Home Domain Blocklist",
        "! Expires: 12 hours",
        f"! Total Domains: {len(domains)}",
        ""
    ]
    for d in domains:
        dns_lines.append(f"||{d}^")
    write_file("dns_blocklist.txt", dns_lines)

    # --- OUTPUT 2: 100% Native Zero-Lag Browser Filter ---
    search_engines = "google.com,bing.com,duckduckgo.com"
    link_cards = "div.MjjYud > div, div.g, div.tF2Cxc, div.WlydOe, div.PmEWq, div.rIRoKf, div.sATSHe, video-voyager, li.b_algo, div[data-ri], div[data-id]"

    browser_lines = [
        "! Title: Zero-Lag AdGuard Home Companion Filter",
        "! Expires: 12 hours",
        f"! Domains Hidden: {len(domains)} | Search Blocks: {len(searches)} | Thirst Terms: {len(thirst)}",
        "",
        "! 1. Website Exceptions",
    ]
    for d in exceptions:
        browser_lines.append(f"@@||{d}^$document")
        browser_lines.append(f"@@||{d}^$elemhide")
    browser_lines.append("")

    # 2. Hide search links, redirects & video cards for blocked domains (Native CSS - 0ms)
    if domains:
        browser_lines.append("! 2. Hide Search Links, Redirects & Video Cards for Blocked Domains")
        for d in domains:
            root_name = d.split(".")[0]
            browser_lines.append(
                f'{search_engines}##{link_cards}:has(a[href*="{d}" i], [data-href*="{d}" i], a[aria-label*="{root_name}" i], img[alt*="{root_name}" i])'
            )
        browser_lines.append("")

    # 2b. Hide Google's DMCA / LumenDatabase copyright removal notices (Native CSS - 0ms)
    browser_lines.append("! 2b. Hide DMCA Copyright Removal Notices")
    browser_lines.append('google.com##div#ofr, div.card-section:has(a[href*="lumendatabase.org" i]), div.uzjuOe:has(a[href*="lumendatabase.org" i])')
    browser_lines.append("")

    # 3. Block search URLs AND hide matching image/video tiles natively (0ms overhead)
    all_search_blocks = sorted(set(searches) | set(thirst))
    if all_search_blocks:
        browser_lines.append("! 3. Search Query Blocks & Native Image/Video Tile Hiding")
        for term in all_search_blocks:
            parts = term.split()
            if len(parts) > 1:
                spaced_slug = "-".join(parts)
                under_slug = "_".join(parts)
                joined = "".join(parts)
                browser_lines.append(f"*{'*'.join(parts)}*$document,xmlhttprequest")
                browser_lines.append(f"*{joined}*$document,xmlhttprequest")
                browser_lines.append(
                    f'{search_engines}##{link_cards}:has(a[href*="{spaced_slug}" i], a[href*="{under_slug}" i], a[href*="{joined}" i], [data-href*="{spaced_slug}" i], [data-href*="{joined}" i], img[alt*="{term}" i], a[aria-label*="{term}" i])'
                )
            elif len(term) >= 4:
                browser_lines.append(f"*{term}*$document,xmlhttprequest")
                browser_lines.append(
                    f'{search_engines}##{link_cards}:has(a[href*="{term}" i], [data-href*="{term}" i], img[alt*="{term}" i], a[aria-label*="{term}" i])'
                )
        browser_lines.append("")

    # 4. Hide ONLY images explicitly blurred by HaramBlur
    browser_lines.append("! 4. Hide Blurred Images Only")
    browser_lines.append('*##img[style*="blur("], video[style*="blur("]')

    write_file("filters.txt", browser_lines)

if __name__ == "__main__":
    main()

