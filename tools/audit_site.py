"""Audit the generated single-page academic website (standard library only)."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from zipfile import ZipFile, BadZipFile
import sys

ROOT = Path(__file__).resolve().parents[1] / "dist"


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.elements = []

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))

    handle_startendtag = handle_starttag


def main():
    page = Page()
    page.feed((ROOT / "index.html").read_text(encoding="utf-8"))
    errors = []
    ids = Counter(a["id"] for _, a in page.elements if "id" in a)
    for ident, count in ids.items():
        if count > 1:
            errors.append(f"Duplicate id: {ident}")
    canonical = next((a.get("href", "") for tag, a in page.elements
                      if tag == "link" and a.get("rel") == "canonical"), "")
    origin = urlsplit(canonical)
    if origin.scheme != "https" or not origin.netloc or not origin.path.endswith("/"):
        errors.append("Canonical URL must be an absolute HTTPS directory URL")
    metadata = {a.get("property") or a.get("name"): a.get("content")
                for tag, a in page.elements if tag == "meta"}
    for label in ("description", "og:title", "og:description", "og:image",
                  "og:image:alt", "og:url", "twitter:card"):
        if not metadata.get(label):
            errors.append(f"Missing metadata: {label}")
    if metadata.get("og:url") != canonical:
        errors.append("Open Graph URL differs from canonical URL")

    references = 0
    downloads = set()
    images = 0

    def resolve(value):
        target = urlsplit(urljoin(canonical, value))
        if (target.scheme, target.netloc) != (origin.scheme, origin.netloc):
            return None
        if not target.path.startswith(origin.path):
            errors.append(f"Local URL outside site base: {value}")
            return None
        path = ROOT / unquote(target.path[len(origin.path):])
        if path.is_dir():
            path /= "index.html"
        if not path.is_file():
            errors.append(f"Missing local file: {value}")
        if target.fragment and path == ROOT / "index.html" and unquote(target.fragment) not in ids:
            errors.append(f"Missing page anchor: {value}")
        return path

    for tag, attrs in page.elements:
        if tag == "img":
            images += 1
            if "alt" not in attrs:
                errors.append(f"Missing image alt: {attrs.get('src')}")
        for attribute in ("aria-controls", "aria-labelledby", "aria-describedby", "for"):
            for ident in (attrs.get(attribute) or "").split():
                if ident not in ids:
                    errors.append(f"Missing {attribute} target: {ident}")
        for attribute in ("href", "src", "poster"):
            value = attrs.get(attribute)
            if not value:
                continue
            references += 1
            path = resolve(value)
            if attribute == "href" and "download" in attrs:
                if path is None:
                    errors.append(f"Download is not local: {value}")
                else:
                    downloads.add(path)
    if metadata.get("og:image"):
        if resolve(metadata["og:image"]) is None:
            errors.append("Social preview image is not local")
    for path in downloads:
        if not path.is_file():
            continue
        if path.stat().st_size == 0:
            errors.append(f"Empty download: {path.name}")
        if path.suffix.lower() == ".zip":
            try:
                with ZipFile(path) as archive:
                    if archive.testzip() is not None:
                        errors.append(f"ZIP failed integrity check: {path.name}")
            except BadZipFile:
                errors.append(f"Invalid ZIP: {path.name}")
        elif path.suffix.lower() == ".pdf":
            with path.open("rb") as pdf:
                if pdf.read(5) != b"%PDF-":
                    errors.append(f"Invalid PDF signature: {path.name}")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Passed: {references} HTML references, {len(ids)} IDs, {images} images, "
          f"{len(downloads)} unique downloads and preview metadata.")
    print("External destinations and browser behavior require separate checks.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
