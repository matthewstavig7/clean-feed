import re
from utils import write_file

def build_media_filters(terms, exceptions, output_path="media_filters.txt"):
    exclude_prefix = ",".join(f"~{d}" for d in exceptions)
    search_engines = "google.com,bing.com,duckduckgo.com"
    video_cards = "div.dURPMd, div.sATSHe, ytd-video-renderer"

    lines = [
        "! Title: Zero-Flash Image & Video Thumbnail Filter",
        "! Expires: 12 hours",
        f"! Active Terms: {len(terms)}",
        ""
    ]

    if terms:
        escaped_terms = "|".join(re.escape(t) for t in terms)
        lines.append("! 1. Video Tab & Video Card Removal")
        lines.append(f"{search_engines},youtube.com#?#{video_cards}:has-text(/\\b({escaped_terms})\\b/i)")
        lines.append("")
        lines.append("! 2. Native Zero-Flash Image Thumbnail Hiding")
        for t in terms:
            lines.append(f'{search_engines}##div[data-ri]:has(img[alt*="{t}" i]), div[data-id]:has(img[alt*="{t}" i])')
            lines.append(f'{exclude_prefix}##img[alt*="{t}" i], img[title*="{t}" i]')

    write_file(output_path, lines)
