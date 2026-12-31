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

    # --- OUTPUT 2: Ultra-Fast Browser Companion Filter ---
    search_engines = "google.com,bing.com,duckduckgo.com"
    link_cards = ":is(div.g, div.tF2Cxc, div.WlydOe, div.PmEWq, div.rIRoKf, div.sATSHe, video-voyager, li.b_algo, div[data-ri], div[data-id])"

    browser_lines = [
        "! Title: Ultra-Fast AdGuard Home Companion Filter",
        "! Expires: 12 hours",
        f"! Domains Hidden: {len(domains)} | Search Blocks: {len(searches)} | Thirst Terms: {len(thirst)}",
        "",
        "! 1. Website Exceptions",
    ]
    for d in exceptions:
        browser_lines.append(f"@@||{d}^$document")
        browser_lines.append(f"@@||{d}^$elemhide")
    browser_lines.append("")

    # 2. Single combined native CSS selector for ALL blocked domains
    if domains:
        domain_conditions = []
        for d in domains:
            domain_conditions.append(f'a[href*="{d}" i]')
            domain_conditions.append(f'[data-href*="{d}" i]')
            root_name = d.split(".")[0]
            if len(root_name) >= 5:
                domain_conditions.append(f'a[aria-label*="{root_name}" i]')
                domain_conditions.append(f'img[alt*="{root_name}" i]')
        browser_lines.append("! 2. Single-Pass Native CSS Domain Hider")
        browser_lines.append(f'{search_engines}##{link_cards}:has({", ".join(domain_conditions)})')
        browser_lines.append("")

    # 3. Network search-bar blocks + single-pass native CSS tile hider
    all_search_blocks = sorted(set(searches) | set(thirst))
    if all_search_blocks:
        browser_lines.append("! 3. Network Search Blocks & Single-Pass Tile Hider")
        tile_conditions = []
        for term in all_search_blocks:
            parts = term.split()
            if len(parts) > 1:
                spaced_slug = "-".join(parts)
                under_slug = "_".join(parts)
                joined = "".join(parts)
                browser_lines.append(f"*{'*'.join(parts)}*$document,xmlhttprequest")
                browser_lines.append(f"*{joined}*$document,xmlhttprequest")
                tile_conditions.extend([
                    f'a[href*="{spaced_slug}" i]',
                    f'a[href*="{under_slug}" i]',
                    f'a[href*="{joined}" i]',
                    f'img[alt*="{term}" i]'
                ])
            elif len(term) >= 5:
                browser_lines.append(f"*{term}*$document,xmlhttprequest")
                tile_conditions.extend([
                    f'a[href*="{term}" i]',
                    f'img[alt*="{term}" i]'
                ])
        if tile_conditions:
            browser_lines.append(f'{search_engines}##{link_cards}:has({", ".join(tile_conditions)})')
        browser_lines.append("")

    # 4. Hide Google "Short videos" shelf & Short Videos tab
    browser_lines.append("! 4. Hide Short Videos in Google Search")
    browser_lines.append('google.com##div.MjjYud:has(span:has-text(/^Short videos$/i), div[role="heading"]:has-text(/^Short videos$/i)), g-section-with-header:has(span:has-text(/^Short videos$/i), div[role="heading"]:has-text(/^Short videos$/i)), div[role="listitem"]:has(span:has-text(/^Short videos$/i)), a[href*="udm=39"]')
    browser_lines.append('*://https://google.com')

    write_file("filters.txt", browser_lines)

if __name__ == "__main__":
    main()
