"""Refresh the offline Stage 4 dashboard's synthetic preview."""

import json
from pathlib import Path

from sentbench.datasets.audit import audit
from sentbench.datasets.public import demo_corpus
from sentbench.datasets.stage4 import overview

page = Path("docs/stages/04-audit.html")
before, marker, rest = page.read_text(encoding="utf-8").partition(
    '<script id="demo" type="application/json">'
)
_, end, after = rest.partition("</script>")
if not marker or not end:
    raise ValueError("Missing dashboard demo marker")
corpus = demo_corpus()
payload = json.dumps(overview(corpus, audit(corpus), demo=True), indent=2).replace("<", "\\u003c")
page.write_text(f"{before}{marker}\n{payload}\n  {end}{after}", encoding="utf-8")
