"""Small string helpers used everywhere."""

import html
import re
from datetime import date
import unicodedata
from urllib.parse import urlsplit

MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December")


def esc(value: object) -> str:
    """HTML-escape a value (None becomes an empty string). Square brackets become entities too, so text written by an app's
    author ("[docs](https://github.com/...)") is shown as written and never turned into a link by `page.decorate_links`."""
    return html.escape(str(value if value is not None else ""), quote=True).replace("[", "&#91;").replace("]", "&#93;")


def paragraphs(text: str) -> str:
    """Plain text with blank-line separated paragraphs -> escaped <p> elements."""
    return "".join(f"<p>{esc(p.strip())}</p>" for p in text.split("\n\n") if p.strip())


def one_line(text: str) -> str:
    """Text on a single line with no link or tag characters: whitespace runs become one space and [ ] ( ) < > are removed.
    For untrusted text placed in plain-text or Markdown-like files (llms.txt, comments)."""
    return re.sub(r"[\[\]()<>]", "", " ".join(str(text).split()))


def code_span(value: object, limit: int = 600) -> str:
    """Untrusted text as Markdown code on one line, for comments and issues: GitHub makes no @mention or link inside it.
    A longer text is cut, with an ellipsis, because GitHub refuses a very long comment."""
    text = one_line(str(value)).replace("`", "'")
    return f"`{text if len(text) <= limit else text[:limit - 1] + '…'}`"


BLOCK_START = re.compile(r"^(#|!|>|\||-|\*|\d+[.)]|<|```|\s{4})")


def lead_paragraph(markdown: str, where: str, limit: int = 160) -> str:
    """The first plain paragraph of a Markdown page, as one line of at most `limit` characters (cut at a word, with an
    ellipsis): the page's meta description. Raises ValueError, naming `where`, when the page has no such paragraph."""
    for block in re.split(r"\n\s*\n", markdown):
        lines = block.strip().splitlines()
        if lines and not BLOCK_START.match(lines[0]):
            plain = re.sub(r"[*_`]", "", re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", " ".join(lines)))
            plain = " ".join(plain.split())
            return plain if len(plain) <= limit else plain[:limit].rsplit(" ", 1)[0].rstrip(",;:.") + "\u2026"
    raise ValueError(f"{where} has no opening paragraph to use as its description")


def slugify(text: str) -> str:
    """ASCII, lowercase, dash-separated: "Iván Hidalgo" -> "ivan-hidalgo"."""
    text = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def long_date(iso: str) -> str:
    """"2026-09-21" (or a longer ISO timestamp) -> "21 September 2026". Raises ValueError for a text that is not a real calendar date
    ("2026-00-10" or "2026-02-30"), so a wrong date is never printed as another one."""
    day = date.fromisoformat(str(iso)[:10])
    return f"{day.day} {MONTHS[day.month - 1]} {day.year}"


def megabytes(size: int) -> str:
    """A byte count in megabytes (10**6 bytes): 317528492 -> "317.5 MB"."""
    return f"{size / 10**6:.1f} MB"


def gigabytes_from_kbytes(kbytes: int) -> str:
    """An installer's `installKBytes` (units of 1024 bytes) as gigabytes (10**9 bytes) with one decimal: 1307878 -> "1.3"."""
    return f"{kbytes * 1024 / 10**9:.1f}"


def plural(n: int, word: str) -> str:
    """plural(1, "app") -> "1 app"; plural(2, "app") -> "2 apps"."""
    return f"{n} {word}{'' if n == 1 else 's'}"


def is_external(url: str) -> bool:
    """True for absolute URLs, mailto:, fragments and protocol-relative links."""
    return bool(re.match(r"^([a-z][a-z0-9+.-]*:|#|//)", str(url), flags=re.I))


def opens_new_tab(url: str, site_url: str) -> bool:
    """Web links that leave the site open in a new tab; site pages, fragments
    and other schemes do not. A link is on the site when it has the site's host name
    and lies under the site's path: on github.io, other projects of the same owner
    (the LabConstrictor-Tools docs) share the host but are other sites."""
    link, site = urlsplit(str(url)), urlsplit(site_url)
    if link.scheme.lower() not in ("http", "https"):
        return False
    if link.hostname != site.hostname:
        return True
    base = site.path.rstrip("/") + "/"
    return not (link.path.rstrip("/") + "/").startswith(base)
