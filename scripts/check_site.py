"""Keep site assets, fragments and cookbook links in sync without network I/O."""
from html.parser import HTMLParser
import json
from pathlib import Path
from xml.etree import ElementTree

site = Path("site")
links = []
ids = set()


class Page(HTMLParser):
    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "id" in values:
            assert values["id"] not in ids, values
            ids.add(values["id"])
        for key in ("href", "src"):
            if key in values:
                links.append(values[key])


html = (site / "index.html").read_text(encoding="utf-8")
Page().feed(html)
json.loads(html.split('type="application/ld+json">')[1].split("</script>")[0])
ElementTree.parse(site / "sitemap.xml")
ElementTree.parse(site / "mark.svg")
prefix = "https://github.com/theomgdev/basira/blob/main/recipes/"
for url in links:
    if url.startswith("#"):
        assert url[1:] in ids, url
    elif not url.startswith("https://"):
        assert (site / url).exists(), url
recipes = {p.name for p in Path("recipes").glob("[!_]*.py")}
assert recipes == {u[len(prefix):] for u in links if u.startswith(prefix)}
print(f"Checked {len(links)} links and {len(recipes)} recipes")
