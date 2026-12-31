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
        ""
    ]
    for d in domains:
        dns_lines.append(f"||{d}^")
    write_file("dns_blocklist.txt", dns_lines)

    # --- OUTPUT 2: Zero-Overlap Browser Companion Filter ---
    search_engines = "google.com,bing.com,duckduckgo.com"
    social_feeds = "reddit.com,x.com"
    search_cards = "div.MjjYud > div, div.g, div.tF2Cxc, div.usJj9c, table.jmjoTe, div.rIRoKf, div.sATSHe, video-voyager, li.b_algo, div[data-ri], div[data-id]"

    browser_lines = [
        "! Title: AdGuard Home Companion Browser Filter",
        "! Expires: 12 hours",
        f"! Domains Hidden: {len(domains)} | Search Blocks: {len(searches)} | Thirst Terms: {len(thirst)}",
        "",
        "! 1. Website Exceptions",
    ]
    for d in exceptions:
        browser_lines.append(f"@@||{d}^$document")
        browser_lines.append(f"@@||{d}^$elemhide")
    browser_lines.append("")

    # 2. Hide search links, sublinks, images & videos pointing to blocked DNS domains
    if domains:
        browser_lines.append("! 2. Hide Search Links & Sublinks Pointing to Blocked DNS Domains")
        for d in domains:
            browser_lines.append(f'{search_engines}##{search_cards}:has(a[href*="{d}" i])')
        browser_lines.append("")

    # 3. Block specific search queries & URLs (auto-expands spaced & no-space names)
    if searches:
        browser_lines.append("! 3. Search Query & URL Path Blocks")
        for term in searches:
            parts = term.split()
            if len(parts) > 1:
                browser_lines.append(f"*{'*'.join(parts)}*$document")
                browser_lines.append(f"*{''.join(parts)}*$document")
            elif len(term) >= 4:
                browser_lines.append(f"*{term}*$document")
        browser_lines.append("")

    # 4. Hide thirst-trap & softcore bait cards
    if thirst:
        escaped_thirst = "|".join(re.escape(t) for t in thirst)
        browser_lines.append("! 4. Thirst-Trap & Softcore Bait Removal")
        browser_lines.append(f"{search_engines}#?#{search_cards}:has-text(/\\b({escaped_thirst})\\b/i)")
        browser_lines.append(f"{social_feeds}#?#article, shreddit-post:has-text(/\\b({escaped_thirst})\\b/i)")
        for t in thirst:
            browser_lines.append(f'{search_engines}##div[data-ri]:has(img[alt*="{t}" i]), div[data-id]:has(img[alt*="{t}" i])')
        browser_lines.append("")

    # 5. Complete removal for Layer 3 Visual AI (Halal View / HaramBlur)
    browser_lines.append("! 5. Complete Removal for Layer 3 Visual AI Flags")
    browser_lines.append('*##img[style*="blur("], video[style*="blur("], [class*="haramblur" i], [class*="halal" i]')
    browser_lines.append(f'{search_engines},{social_feeds}##div.MjjYud > div:has([style*="blur("], [class*="halal" i]), div[data-ri]:has([style*="blur("], [class*="halal" i]), div[data-id]:has([style*="blur("], [class*="halal" i]), article:has([style*="blur("], [class*="halal" i]), shreddit-post:has([style*="blur("], [class*="halal" i])')

    write_file("filters.txt", browser_lines)

if __name__ == "__main__":
    main()
