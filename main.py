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

    # --- OUTPUT 2: Silent Universal Zero-Lag Companion Filter ---
    search_engines = "google.com,bing.com,duckduckgo.com,https://brave.com,yahoo.com,startpage.com"
    universal_cards = ":is(div.MjjYud:not(:has(div.MjjYud)), div.N54PNb, div.srKXP, div.g, div.tF2Cxc, div.WlydOe, div.PmEWq, div.rIRoKf, div.sATSHe, video-voyager, li.b_algo, article, aside, div[data-ri], div[data-id])"

    browser_lines = [
        "! Title: Silent Universal Companion Filter",
        "! Expires: 12 hours",
        f"! Domains Hidden: {len(domains)} | Search Blocks: {len(searches)} | Thirst Terms: {len(thirst)}",
        "",
        "! 1. Website Exceptions",
    ]
    for d in exceptions:
        browser_lines.append(f"@@||{d}^$document")
        browser_lines.append(f"@@||{d}^$elemhide")
    browser_lines.append("")

    # 2. Silently hide individual search & video cards for blocked domains across all engines
    if domains:
        browser_lines.append(
            "! 2. Hide Individual Search & Video Cards for Blocked Domains"
        )
        for d in domains:
            root_name = d.split(".")[0]
            if len(root_name) >= 5:
                browser_lines.append(
                    f'{search_engines}##{universal_cards}:has(a[href*="{d}" i], [data-href*="{d}" i], a[aria-label*="{root_name}" i], img[alt*="{root_name}" i])'
                )
            else:
                browser_lines.append(
                    f'{search_engines}##{universal_cards}:has(a[href*="{d}" i], [data-href*="{d}" i])'
                )
        browser_lines.append("")

    # 3. Silently hide individual image/video tiles matching blocked searches or thirst terms
    all_search_blocks = sorted(set(searches) | set(thirst))
    if all_search_blocks:
        browser_lines.append(
            "! 3. Individual Image/Video Tile Hiding (Silent, No Strict-Blocking)"
        )
        for term in all_search_blocks:
            parts = term.split()
            if len(parts) > 1:
                spaced_slug = "-".join(parts)
                under_slug = "_".join(parts)
                joined = "".join(parts)
                browser_lines.append(
                    f'{search_engines}##{universal_cards}:has(a[href*="{spaced_slug}" i], a[href*="{under_slug}" i], a[href*="{joined}" i], img[alt*="{term}" i])'
                )
            elif len(term) >= 5:
                browser_lines.append(
                    f'{search_engines}##{universal_cards}:has(a[href*="{term}" i], img[alt*="{term}" i])'
                )
        browser_lines.append("")

    # 4. Remove Google Short Videos shelf
    browser_lines.append("! 4. Remove Short Videos Shelf")
    browser_lines.append("google.com##div.MjjYud:has(.VaiWld)")
    browser_lines.append("")

    # 5. Silently wipe full results area (including Knowledge Panels & Profiles) when searching blocked terms,
    #    and hide individual cards/sidebars mentioning blocked terms or domains on normal searches
    browser_lines.append(
        "! 5. Silent Full-Results Wipe on Blocked Searches & Card/Sidebar Text Hiding"
    )
    text_targets = ":is(article, aside, li.b_algo, div.tF2Cxc, div.N54PNb, div.MjjYud:not(:has(div.MjjYud)), div#rhs, div[data-id])"
    results_containers = ":is(div#rcnt, div#b_content, div#web_content_wrapper, section#results, main)"
    for d in domains:
        escaped_d = re.escape(d)
        browser_lines.append(
            f"{search_engines}##{text_targets}:has-text(/{escaped_d}/i)"
        )
    for term in all_search_blocks:
        if len(term) >= 5:
            escaped_term = re.escape(term)
            browser_lines.append(
                f"{search_engines}##{text_targets}:has-text(/{escaped_term}/i)"
            )
            # Silently hide the entire results + sidebar + Profiles area when a blocked search query runs
            browser_lines.append(
                f"{search_engines}##{results_containers}:has-text(/{escaped_term}/i)"
            )

    write_file("filters.txt", browser_lines)

if __name__ == "__main__":
    main()
