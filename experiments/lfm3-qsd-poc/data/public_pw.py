"""ProofWriter (AllenAI official V2020.12.3, OWA) importer: parse the symbolic form, recheck every label with the QSD oracle.
Used only as a separate public benchmark, never for training (no licence found in the official release)."""
from __future__ import annotations
import hashlib, json, re, zipfile
from qsd import Atom, Rule, apply_policy, closure_with_provenance

ROOT = "proofwriter-dataset-V2020.12.3/OWA"
VARS = {"something", "someone"}
TOK = re.compile(r'"[^"]*"|\(|\)|->')


def _parse(s):
    toks, i = TOK.findall(s), 0
    def node():
        nonlocal i
        t = toks[i]; i += 1
        if t == "(":
            out = []
            while toks[i] != ")":
                out.append(node())
            i += 1
            return out
        return t.strip('"') if t != "->" else "->"
    return node()


def _atom(t):
    a, rel, b, pol = t
    a = "?x" if a in VARS else a
    neg = pol in ("-", "~")
    if rel == "is":
        return Atom(b, (a,), negated=neg)
    return Atom(rel, (a, "?x" if b in VARS else b), negated=neg)


def parse_theory(rec):
    facts = [_atom(_parse(t["representation"])) for t in rec["triples"].values()]
    rules = []
    for r in rec["rules"].values():
        lhs, arrow, rhs = _parse(r["representation"])
        assert arrow == "->"
        rules.append(Rule(tuple(_atom(x) for x in lhs), _atom(rhs)))
    return facts, rules


def entities(facts, rules, queries):
    out = {x for a in facts for x in a.args}
    out |= {x for r in rules for a in (*r.premises, r.conclusion) for x in a.args}
    out |= {x for q in queries for x in q.args}
    return sorted(x for x in out if not x.startswith("?"))


def label(v):
    return {True: "True", False: "False"}.get(v, v)


def theory_key(rec):
    """Order-free hash of the theory's sentences (for cross-config and cross-dataset duplicate checks)."""
    sents = sorted(norm(t["text"]) for t in (*rec["triples"].values(), *rec["rules"].values()))
    return hashlib.sha256("|".join(sents).encode()).hexdigest()[:20]


def norm(s):
    return re.sub(r"\s+", " ", s.strip().lower().rstrip("."))


def iter_config(zip_path, cfg, split="test"):
    with zipfile.ZipFile(zip_path) as z, z.open(f"{ROOT}/{cfg}/meta-{split}.jsonl") as f:
        for line in f:
            yield json.loads(line)


def check_record(rec):
    """Yields (qid, question_text, official_label, oracle_label, qdep, query_atom) for every question of one theory."""
    facts, rules = parse_theory(rec)
    qs = {k: _atom(_parse(q["representation"])) for k, q in rec["questions"].items()}
    closed, _ = closure_with_provenance(facts, rules, entities=entities(facts, rules, qs.values()))
    for k, q in rec["questions"].items():
        yield k, q["question"], label(q["answer"]), apply_policy(closed, qs[k], mode="open_ternary"), q.get("QDep"), qs[k]
