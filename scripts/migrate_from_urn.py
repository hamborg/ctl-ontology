"""Move data written with the draft namespace urn:kgov:control# to the published one.

    python scripts/migrate_from_urn.py input.ttl output.ttl

Replaces the namespace in every IRI and keeps the prefix `ctl`. All term names
are unchanged between the draft and version 0.1.0.
"""
import sys

from rdflib import Graph, URIRef

OLDS = ("urn:kgov:control#", "https://hamborg.github.io/ctl-namespace#")  # draft, and the address before the repo was renamed
NEW = "https://hamborg.github.io/ctl-ontology#"


def swap(term):
    if isinstance(term, URIRef):
        for old in OLDS:
            if str(term).startswith(old):
                return URIRef(NEW + str(term)[len(old):])
    return term


def main(src: str, dst: str) -> None:
    g = Graph().parse(src)
    out = Graph()
    for prefix, ns in g.namespaces():
        out.bind(prefix, NEW if str(ns) in OLDS else ns, override=True, replace=True)
    out.bind("ctl", NEW, override=True, replace=True)
    n = 0
    for s, p, o in g:
        t = (swap(s), swap(p), swap(o))
        n += t != (s, p, o)
        out.add(t)
    out.serialize(dst, format="turtle", encoding="utf-8")
    print(f"{n} of {len(g)} triples changed; written to {dst}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
