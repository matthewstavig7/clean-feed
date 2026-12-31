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

    # --- OUTPUT 2: Zero-Lag Browser Companion Filter ---
    search_engines = "google.com,bing.com,duckduckgo.com"
    link_cards = ":is(div.MjjYud:not(:has(div.MjjYud:has(h3))), div.N54PNb, div.srKXP, div.g, div.tF2Cxc, div.WlydOe, div.PmEWq, div.rIRoKf, div.sATSHe, video-voyager, li.b_algo, div[data-ri], div[data-id])"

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

    # 2. Hide individual search & video cards for blocked domains
    if domains:
        browser_lines.append(
            "! 2. Hide Individual Search & Video Cards for Blocked Domains"
        )
        for d in domains:
            root_name = d.split(".")[0]
            escaped_domain = re.escape(d)
            if len(root_name) >= 5:
                browser_lines.append(
                    f'{search_engines}##{link_cards}:has(a[href*="{d}" i], [data-href*="{d}" i], a[aria-label*="{root_name}" i], img[alt*="{root_name}" i], :is(cite, span, h3):has-text(/{escaped_domain}/i))'
                )
            else:
                browser_lines.append(
                    f'{search_engines}##{link_cards}:has(a[href*="{d}" i], [data-href*="{d}" i], :is(cite, span, h3):has-text(/{escaped_domain}/i))'
                )
        browser_lines.append("")

    # 3. Block search URLs AND hide matching individual image/video tiles & text cards
    all_search_blocks = sorted(set(searches) | set(thirst))
    if all_search_blocks:
        browser_lines.append(
            "! 3. Search Query Blocks & Individual Image/Video/Text Tile Hiding"
        )
        for term in all_search_blocks:
            parts = term.split()
            escaped_term = re.escape(term)
            if len(parts) > 1:
                spaced_slug = "-".join(parts)
                under_slug = "_".join(parts)
                joined = "".join(parts)
                browser_lines.append(f"*{'*'.join(parts)}*$document,xmlhttprequest")
                browser_lines.append(f"*{joined}*$document,xmlhttprequest")
                browser_lines.append(
                    f'{search_engines}##{link_cards}:has(a[href*="{spaced_slug}" i], a[href*="{under_slug}" i], a[href*="{joined}" i], img[alt*="{term}" i], :is(h3, span, div):has-text(/{escaped_term}/i))'
                )
            elif len(term) >= 5:
                browser_lines.append(f"*{term}*$document,xmlhttprequest")
                browser_lines.append(
                    f'{search_engines}##{link_cards}:has(a[href*="{term}" i], img[alt*="{term}" i], :is(h3, span, div):has-text(/{escaped_term}/i))'
                )
        browser_lines.append("")

    # 4. Remove the entire Short Videos shelf
    browser_lines.append("! 4. Remove Entire Short Videos Shelf")
    browser_lines.append("google.com##div.MjjYud:has(.VaiWld)")

    write_file("filters.txt", browser_lines)


if __name__ == "__main__":
    main()

