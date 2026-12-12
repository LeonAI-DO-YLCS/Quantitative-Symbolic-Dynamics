"""QSD-oracle generators for the two internal tasks, with FLIP/HOLD variants and structure hashes.

horn: open-world rule reasoning (True / False / Unknown), oracle = qsd closure_with_provenance + apply_policy(open_ternary).
dag:  prerequisite order (Yes / No), oracle = qsd compare_order_closure.
Every item keeps its symbolic input; `verify()` recomputes the answer from it.
"""
from __future__ import annotations
import hashlib, json, random
from qsd import Atom, Rule, apply_policy, closure_with_provenance, compare_order_closure, minimal_support_dag, negate

VOCAB = {  # disjoint name pools: "train" for practice/check/in-distribution exam, "transfer" only for the exam
    # train words avoid ProofWriter's names/attributes so the public benchmark stays a vocabulary transfer test
    "train": dict(ents=["Ada", "Ben", "Cleo", "Dino", "Eli", "Faye", "Gus", "Hana"],
                  attrs=["bright", "clever", "dusty", "fancy", "glad", "heavy", "lazy", "merry", "noisy", "proud", "shy", "tidy"],
                  steps=["Alder", "Birch", "Cedar", "Elm", "Fir", "Hazel", "Larch", "Maple", "Oak", "Pine", "Rowan", "Willow"]),
    "transfer": dict(ents=["Ivo", "Jun", "Kemi", "Lior", "Mara", "Nils", "Oona", "Pavel"],
                     attrs=["brisk", "calm", "daring", "eager", "fluent", "gentle", "hardy", "keen", "lucid", "nimble", "poised", "vivid"],
                     steps=["Amber", "Basalt", "Cobalt", "Flint", "Garnet", "Jasper", "Marble", "Onyx", "Quartz", "Slate", "Topaz", "Zircon", "Agate", "Beryl", "Coral", "Jet"]),
}
HORN_ASK = {"train": "Based only on the facts and rules above, is the statement True, False, or Unknown? Answer with one word.",
            "transfer": "Using nothing but the information given, decide whether the claim is True, False or Unknown. Reply with a single word."}
DAG_ASK = {"train": "Answer Yes or No.", "transfer": "Reply with Yes or No only."}


# ---------- oracles ----------
def horn_oracle(facts, rules, query):
    closed, prov = closure_with_provenance(facts, rules)
    label = apply_policy(closed, query, mode="open_ternary")  # raises on an inconsistent closure
    hit = query if query in closed else negate(query) if negate(query) in closed else None
    if hit is None:
        return label, None, ()
    depth = {}
    def d(a):
        if a not in depth:
            depth[a] = 0 if a in facts else 1 + max(d(p) for p in prov[a][1])
        return depth[a]
    support = tuple(a for a in minimal_support_dag(facts, prov, hit) if a in facts)
    return label, d(hit), support


def dag_oracle(edges, a, b):
    return "Yes" if compare_order_closure(edges, a, b) == "gt" else "No"


# ---------- rendering ----------
def _fact(f, style):
    neg = " not" if f.negated else ""
    return f"{f.args[0]} is{neg} {f.predicate}." if style == "train" else f"It is known that {f.args[0]} is{neg} {f.predicate}."


def _rule(r, style):
    prem = [("not " if p.negated else "") + p.predicate for p in r.premises]
    concl = ("not " if r.conclusion.negated else "") + r.conclusion.predicate
    if style == "train":
        return f"If someone is {' and they are '.join(prem)} then they are {concl}."
    return f"Anyone who is {' and who is '.join(prem)} is also {concl}."


def _order(seed, sents):
    """Seeded order that depends only on each sentence (polarity ignored), so a pair's two texts differ only at the edit."""
    return sorted(sents, key=lambda t: hashlib.md5(f"{seed}|{t.replace(' not', '')}".encode()).hexdigest())


def render_horn(item, style):
    sents = _order(item["seed"], [_fact(f, style) for f in item["facts"]] + [_rule(r, style) for r in item["rules"]])
    q = item["query"]
    stmt = f"{q.args[0]} is{' not' if q.negated else ''} {q.predicate}."
    lead = "Statement" if style == "train" else "Claim"
    return " ".join(sents) + f"\n{lead}: {stmt}\n{HORN_ASK[style]}"


def render_dag(item, style):
    edges = sorted(item["edges"], key=lambda e: hashlib.md5(f"{item['seed']}|{e}".encode()).hexdigest())
    a, b = item["query"]
    if style == "train":
        lines = [f"Step {u} must be finished before step {v} can start." for u, v in edges]
        ask = f"Must step {a} be finished before step {b} can start?"
    else:  # reversed wording: dependency stated from the later step's side
        lines = [f"Stage {v} depends on stage {u}." for u, v in edges]
        ask = f"Does stage {b} depend, directly or indirectly, on stage {a}?"
    return " ".join(lines) + f"\n{ask} {DAG_ASK[style]}"


# ---------- structure hash (Weisfeiler-Lehman over a labelled graph: isomorphic inputs always collide) ----------
def _wl(nodes, edges, rounds=4):
    lab = dict(nodes)
    adj = {n: [] for n in lab}
    for u, v, l in edges:
        adj[u].append((l, v)); adj[v].append(("~" + l, u))
    for _ in range(rounds):
        lab = {n: hashlib.sha1((lab[n] + "|" + ",".join(sorted(l + ":" + lab[m] for l, m in adj[n]))).encode()).hexdigest()[:16] for n in lab}
    return hashlib.sha256("|".join(sorted(lab.values())).encode()).hexdigest()[:20]


def horn_hash(facts, rules, query):
    nodes, edges = {}, []
    def name(kind, x):
        nodes.setdefault(f"{kind}:{x}", kind); return f"{kind}:{x}"
    for i, f in enumerate(facts):
        n = f"f{i}"; nodes[n] = "fact" + "-+"[not f.negated]
        edges += [(n, name("e", f.args[0]), "subj"), (n, name("a", f.predicate), "attr")]
    for i, r in enumerate(rules):
        n = f"r{i}"; nodes[n] = "rule"
        edges += [(n, name("a", p.predicate), "prem" + "-+"[not p.negated]) for p in r.premises]
        edges.append((n, name("a", r.conclusion.predicate), "concl" + "-+"[not r.conclusion.negated]))
    nodes["q"] = "query" + "-+"[not query.negated]
    edges += [("q", name("e", query.args[0]), "subj"), ("q", name("a", query.predicate), "attr")]
    return "h-" + _wl(nodes, edges)


def dag_hash(edges, query):
    a, b = query
    nodes = {n: "a" if n == a else "b" if n == b else "n" for e in edges for n in e}
    nodes.setdefault(a, "a"); nodes.setdefault(b, "b")
    return "d-" + _wl(nodes, [(u, v, "before") for u, v in edges])


# ---------- horn generator ----------
def _horn_theory(rng, voc, n_rules):
    ents = rng.sample(voc["ents"], rng.randint(2, 3))
    attrs = rng.sample(voc["attrs"], rng.randint(7, 10))
    facts = list(dict.fromkeys(Atom(rng.choice(attrs), (rng.choice(ents),), negated=rng.random() < 0.2) for _ in range(rng.randint(3, 6))))
    rules = []
    for _ in range(rng.randint(*n_rules)):
        prem = rng.sample(attrs, rng.choice((1, 1, 2)))
        concl = rng.choice([x for x in attrs if x not in prem])
        rules.append(Rule(tuple(Atom(p, ("?x",), negated=rng.random() < 0.12) for p in prem), Atom(concl, ("?x",), negated=rng.random() < 0.25)))
    return ents, attrs, facts, rules


def _horn_item(facts, rules, query, seed, extra=None):
    label, depth, support = horn_oracle(facts, rules, query)
    return dict(task="horn", seed=seed, facts=tuple(facts), rules=tuple(rules), query=query, answer=label, depth=depth,
                support=support, struct=horn_hash(facts, rules, query), **(extra or {}))


def gen_horn(seed, want, voc_name="train", depth_range=(0, 3), n_rules=(3, 6)):
    """One horn item with answer `want` (True/False/Unknown); retries deterministically."""
    voc = VOCAB[voc_name]
    target = random.Random(seed).randint(*depth_range)  # drawn once: retries must not favour easy depths
    for k in range(10_000):
        rng = random.Random(seed * 10_007 + k)
        ents, attrs, facts, rules = _horn_theory(rng, voc, n_rules)
        try:
            closed, _ = closure_with_provenance(facts, rules)
            if any(negate(a) in closed for a in closed):
                continue
        except Exception:
            continue
        if want == "Unknown":
            pool = [Atom(a, (e,), negated=n) for a in attrs for e in ents for n in (False, True)
                    if Atom(a, (e,)) not in closed and Atom(a, (e,), negated=True) not in closed]
            concl = {r.conclusion.predicate for r in rules}
            pool = [q for q in pool if q.predicate in concl] or pool  # prefer "rule conclusion" decoys
            if not pool:
                continue
            q = rng.choice(pool)
        else:
            derived = sorted((a for a in closed if a.args), key=repr)  # sorted: set order is not reproducible
            items = [(a, horn_oracle(facts, rules, a)[1]) for a in derived]
            items = [(a, d) for a, d in items if d == target]
            if not items:
                continue
            a, _ = rng.choice(items)
            q = a if want == "True" else negate(a)
        it = _horn_item(facts, rules, q, seed * 10_007 + k, dict(attrs=attrs, ents=ents))
        assert it["answer"] == want
        return it
    raise RuntimeError("no horn item")


def horn_variant(item, kind, rng, only=None):
    """FLIP (answer must change) or HOLD (answer must stay) edit, oracle-checked. Returns (variant, edit) or None."""
    facts, rules, q, ans = list(item["facts"]), list(item["rules"]), item["query"], item["answer"]
    cands = []
    if ans in ("True", "False"):
        sup = item["support"]
        if kind == "flip":
            cands += [("remove_support_fact", [f for f in facts if f != x], rules, x) for x in sup]
            last = [i for i, r in enumerate(rules) if r.conclusion.predicate == q.predicate]
            cands += [("negate_rule_conclusion", facts, rules[:i] + [Rule(rules[i].premises, negate(rules[i].conclusion))] + rules[i + 1:], rules[i]) for i in last]
        else:
            cands += [("remove_irrelevant_fact", [f for f in facts if f != x], rules, x) for x in facts if x not in sup]
            cands += [("add_irrelevant_fact", facts + [x], rules, x) for x in _new_facts(item, rng)]
    else:
        add = [("add_fact", facts + [x], rules, x) for x in _new_facts(item, rng)]
        cands += add if kind == "flip" else add + [("remove_fact", [f for f in facts if f != x], rules, x) for x in facts]
    cands = [c for c in cands if only is None or c[0] == only]
    rng.shuffle(cands)
    for edit, f2, r2, x in cands:
        try:
            v = _horn_item(f2, r2, q, item["seed"], dict(attrs=item["attrs"], ents=item["ents"]))
            closed, _ = closure_with_provenance(f2, r2)
            if any(negate(a) in closed for a in closed):
                continue
        except Exception:
            continue
        if (v["answer"] != ans) == (kind == "flip") and len(f2) >= 2:
            if kind == "flip" and edit != "negate_rule_conclusion" and ans in ("True", "False") and v["answer"] != "Unknown":
                continue
            return v, dict(edit=edit, target=str(x))
    return None


def _new_facts(item, rng):
    pool = [Atom(a, (e,), negated=rng.random() < 0.2) for a in item["attrs"] for e in item["ents"]]
    have = {Atom(f.predicate, f.args) for f in item["facts"]} | {Atom(item["query"].predicate, item["query"].args)}
    pool = [x for x in pool if Atom(x.predicate, x.args) not in have]  # never add the asked statement itself
    rng.shuffle(pool)
    return pool[:40]


# ---------- dag generator ----------
def gen_dag(seed, want, voc_name="train", n_range=(5, 8), path_range=(1, 4)):
    voc = VOCAB[voc_name]
    target = random.Random(seed).randint(*path_range)  # drawn once, as in gen_horn
    for k in range(10_000):
        rng = random.Random(seed * 10_009 + k)
        nodes = rng.sample(voc["steps"], rng.randint(*n_range))
        p = rng.uniform(0.2, 0.4)
        edges = tuple((nodes[i], nodes[j]) for i in range(len(nodes)) for j in range(i + 1, len(nodes)) if rng.random() < p)
        if len(edges) < len(nodes) - 1:
            continue
        pairs = [(a, b) for a in nodes for b in nodes if a != b]
        dist = _dists(edges)
        if want == "Yes":
            ok = [(a, b) for a, b in pairs if dist.get((a, b)) == target]
        else:  # half reversed-order decoys (b before a), half unrelated pairs
            rev = [(a, b) for a, b in pairs if (b, a) in dist]
            unrel = [(a, b) for a, b in pairs if (a, b) not in dist and (b, a) not in dist]
            ok = rev if (rng.random() < 0.5 and rev) else unrel or rev
        if not ok:
            continue
        qa, qb = rng.choice(ok)
        it = dict(task="dag", seed=seed * 10_009 + k, nodes=tuple(nodes), edges=edges, query=(qa, qb),
                  answer=dag_oracle(edges, qa, qb), depth=dist.get((qa, qb)), struct=dag_hash(edges, (qa, qb)))
        assert it["answer"] == want
        return it
    raise RuntimeError("no dag item")


def _dists(edges):
    succ = {}
    for u, v in edges:
        succ.setdefault(u, []).append(v)
    out = {}
    for s in {u for u, _ in edges}:
        frontier, d = [s], 0
        seen = set()
        while frontier:
            d += 1
            nxt = [v for u in frontier for v in succ.get(u, []) if v not in seen]
            for v in nxt:
                seen.add(v); out.setdefault((s, v), d)
            frontier = nxt
    return out


def dag_variant(item, kind, rng):
    edges, (a, b), ans = list(item["edges"]), item["query"], item["answer"]
    dist = _dists(edges)
    nodes = item["nodes"]
    if ans == "Yes":
        cands = [("remove_edge", [e for e in edges if e != x], x) for x in edges]
    else:
        new = [(u, v) for u in nodes for v in nodes if u != v and (u, v) not in edges and (v, u) not in dist and nodes.index(u) < nodes.index(v)]
        cands = [("add_edge", edges + [x], x) for x in new]
    if kind == "hold":
        extra = [(u, v) for u in nodes for v in nodes if u != v and (u, v) not in edges and (v, u) not in dist and nodes.index(u) < nodes.index(v)]
        cands = cands + [("add_edge", edges + [x], x) for x in extra] if ans == "Yes" else cands + [("remove_edge", [e for e in edges if e != x], x) for x in edges]
    rng.shuffle(cands)
    for edit, e2, x in cands:
        v = dict(item, edges=tuple(e2), answer=dag_oracle(e2, a, b), depth=_dists(e2).get((a, b)), struct=dag_hash(e2, (a, b)))
        if (v["answer"] != ans) == (kind == "flip"):
            return v, dict(edit=f"{edit}{'_irrelevant' if kind == 'hold' else ''}", target=f"{x[0]}->{x[1]}")
    return None


def verify(item):
    """Recompute the answer from the symbolic input with the QSD oracle."""
    if item["task"] == "horn":
        return horn_oracle(item["facts"], item["rules"], item["query"])[0] == item["answer"]
    return dag_oracle(item["edges"], *item["query"]) == item["answer"]


def symbolic(item):
    """JSON-safe symbolic input (kept outside the model text)."""
    if item["task"] == "horn":
        A = lambda x: [x.predicate, list(x.args), x.negated]
        return dict(facts=[A(f) for f in item["facts"]], rules=[[[A(p) for p in r.premises], A(r.conclusion)] for r in item["rules"]], query=A(item["query"]))
    return dict(edges=[list(e) for e in item["edges"]], query=list(item["query"]))
