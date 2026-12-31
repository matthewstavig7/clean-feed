import re

def build_media_filters(terms, exceptions):
    exclude_prefix = ",".join(f"~{d}" for d in exceptions)
    search_engines = "google.com,bing.com,duckduckgo.com"
    video_cards = "div.dURPMd, div.sATSHe, ytd-video-renderer"

    lines = []
    if terms:
        escaped_terms = "|".join(re.escape(t) for t in terms)
        lines.append("! 4. Video Tab & Video Card Removal")
        lines.append(f"{search_engines},youtube.com#?#{video_cards}:has-text(/\\b({escaped_terms})\\b/i)")
        lines.append("")
        lines.append("! 5. Native Zero-Flash Image Thumbnail Hiding")
        for t in terms:
            lines.append(f'{search_engines}##div[data-ri]:has(img[alt*="{t}" i]), div[data-id]:has(img[alt*="{t}" i])')
            lines.append(f'{exclude_prefix}##img[alt*="{t}" i], img[title*="{t}" i]')

    return lines
