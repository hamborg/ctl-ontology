"""Build the CTL documentation site into docs/.

Run from the repository root:  python scripts/build.py
Reads ctl.ttl (the source of truth) and writes:
  docs/index.html                 documentation page (pyLODE + hand-written introduction)
  docs/ctl.{ttl,rdf,jsonld,nt}    current version in four serializations
  docs/<version>/                 the same files and page under the version number
  docs/<old version>/ctl.*        archived versions from versions/ctl-<version>.ttl
  docs/examples/*                 examples
"""
import re
import shutil
import warnings
from pathlib import Path

import markdown
from pylode import OntPub
from rdflib import Graph, URIRef, OWL, RDF, RDFS

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
ONT = URIRef("https://hamborg.github.io/ctl-namespace")
NS = "https://hamborg.github.io/ctl-namespace#"
FORMATS = {"ttl": "turtle", "rdf": "xml", "jsonld": "json-ld", "nt": "nt"}


def serialize(g: Graph, folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for ext, fmt in FORMATS.items():
        g.serialize(folder / f"ctl.{ext}", format=fmt, encoding="utf-8")


def check_examples(g: Graph) -> None:
    """Every ctl term used in the examples must be defined in ctl.ttl."""
    defined = {str(s) for s in g.subjects() if str(s).startswith(NS)}
    for ex in sorted((ROOT / "examples").glob("*.ttl")):
        used = {str(t) for triple in Graph().parse(ex) for t in triple if str(t).startswith(NS)}
        missing = sorted(used - defined)
        assert not missing, f"{ex.name} uses undefined terms: {missing}"


def individuals() -> str:
    """pyLODE does not list named individuals, so the introduction does, with anchors at their IRIs."""
    g = Graph().parse(ROOT / "ctl.ttl")
    rows = []
    for cls in sorted(g.subjects(RDF.type, OWL.Class)):
        members = sorted(i for i in g.subjects(RDF.type, cls) if (i, RDF.type, OWL.NamedIndividual) in g)
        for i in members:
            name = str(i)[len(NS):]
            rows.append(f'<tr id="{name}"><td><code>ctl:{name}</code></td><td><a href="#{str(cls)[len(NS):]}">'
                        f'{g.value(cls, RDFS.label)}</a></td><td>{g.value(i, RDFS.comment)}</td></tr>')
    return ("<table><tr><th>Individual</th><th>Member of</th><th>Meaning</th></tr>"
            + "".join(rows) + "</table>")


def page(version: str) -> str:
    html = OntPub(str(ROOT / "ctl.ttl")).make_html()

    intro = (ROOT / "scripts" / "intro.html").read_text(encoding="utf-8")
    intro = intro.replace("__VERSION__", version).replace("__INDIVIDUALS__", individuals())
    changelog_md = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    changelog_md = re.sub(r"^# Changelog\s*", "", changelog_md)
    changelog = ('<div class="section" id="changelog"><h2>Changelog</h2>'
                 + markdown.markdown(changelog_md) + "</div>")

    anchor = '<div class="section" id="classes">'
    assert anchor in html, "pyLODE output changed; update the anchor"
    html = html.replace(anchor, intro + "\n" + anchor, 1)
    html = html.replace('<div id="namespaces"', changelog + '\n<div id="namespaces"', 1) \
        if '<div id="namespaces"' in html else html.replace(
            "</div>\n    <div id=\"toc\">", changelog + "</div>\n    <div id=\"toc\">", 1)

    toc_anchor = '<a href="#classes">Classes</a>'
    toc_intro = '<a href="#introduction">Introduction</a></h4></li><li><h4>'
    html = html.replace(toc_anchor, toc_intro + toc_anchor, 1)
    ns_anchor = '<a href="#namespaces">'
    if ns_anchor in html:
        html = html.replace(ns_anchor, '<a href="#changelog">Changelog</a></h4></li><li><h4>' + ns_anchor, 1)

    style = ("<style>#introduction pre{background:#f6f8fa;padding:10px 14px;border-radius:6px;"
             "overflow-x:auto}#introduction table{border-collapse:collapse;margin:8px 0}"
             "#introduction td,#introduction th{border:1px solid #ddd;padding:4px 8px;text-align:left;"
             "vertical-align:top}#changelog h2+h2,#changelog h3{margin-top:1.2em}</style></head>")
    return html.replace("</head>", style, 1)


def main() -> None:
    g = Graph().parse(ROOT / "ctl.ttl")
    version = str(g.value(ONT, OWL.versionInfo))
    check_examples(g)

    if DOCS.exists():
        shutil.rmtree(DOCS)
    DOCS.mkdir()
    serialize(g, DOCS)
    serialize(g, DOCS / version)
    for old in sorted((ROOT / "versions").glob("ctl-*.ttl")):
        serialize(Graph().parse(old), DOCS / old.stem.removeprefix("ctl-"))
    shutil.copytree(ROOT / "examples", DOCS / "examples")

    html = page(version)
    (DOCS / "index.html").write_text(html, encoding="utf-8")
    (DOCS / version / "index.html").write_text(html.replace('href="', 'href="../').replace(
        'href="../http', 'href="http').replace('href="../#', 'href="#'), encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Built CTL {version} into {DOCS}")


if __name__ == "__main__":
    main()
