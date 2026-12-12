"""P2 build: internal QSD-verified practice/check/exam sets + separate ProofWriter public benchmark + all checks.

Run from experiments/lfm3-qsd-poc:  .venv/Scripts/python data/build.py
Outputs: data/out/internal/*.jsonl (model text only), data/out/manifests/*.jsonl (metadata), data/out/public/ (not in git),
         data/out/reports/p2_report.json, data/out/reports/p2_examples.md
"""
from __future__ import annotations
import collections, glob, hashlib, json, pathlib, random, re, sys, zlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, r"C:\LeonAI-DO\dev\Geometric-Reasoner-124M")
import pyarrow.parquet as pq
from transformers import AutoTokenizer
from trl.data_utils import apply_chat_template as trl_render
from qsd import Atom, Rule
import qsdgen as g
import public_pw as pw

SEED = 20261212
MODEL = r"C:\LeonAI-DO\AI MODELS\bin\LiquidAI\LFM3-1.7B"
OUT = pathlib.Path("data/out")
PW_ZIP = "data/raw/proofwriter-official/proofwriter-dataset-V2020.12.3.zip"
KW = {"enable_thinking": False}
tok = AutoTokenizer.from_pretrained(MODEL)
TRAIN_STRUCTS: set[str] = set()


def sd(*parts):
    return zlib.crc32("|".join(map(str, (SEED, *parts))).encode())


# ---------- group builders ----------
HORN_FLIP_PLAN = [("negate_rule_conclusion", "True"), ("negate_rule_conclusion", "False"), ("remove_support_fact", "True"),
                  ("remove_support_fact", "False"), ("add_fact", "Unknown"), ("add_fact", "Unknown")]  # equal T/F/U on both sides
HOLD_LABELS = {"horn": ["True", "False", "Unknown"], "dag": ["Yes", "No"]}


def build_groups(split, task, n_flip, n_hold, voc="train", seen=None, **kw):
    """Groups of 2 items (original + oracle-checked FLIP or HOLD variant)."""
    out, seen = [], seen if seen is not None else set()
    plan = [("flip", i) for i in range(n_flip)] + [("hold", i) for i in range(n_hold)]
    for kind, i in plan:
        for attempt in range(500):
            s = sd(split, task, kind, i, attempt)
            rng = random.Random(s)
            if task == "horn":
                only, want = HORN_FLIP_PLAN[i % 6] if kind == "flip" else (None, HOLD_LABELS["horn"][i % 3])
                orig = g.gen_horn(s, want, voc, **kw)
                res = g.horn_variant(orig, kind, rng, only=only)
            else:
                want = HOLD_LABELS["dag"][i % 2]
                orig = g.gen_dag(s, want, voc, **kw)
                res = g.dag_variant(orig, kind, rng)
            if not res:
                continue
            var, edit = res
            structs = {orig["struct"], var["struct"]}
            if structs & seen or structs & (TRAIN_STRUCTS if split != "train" else set()) or len(structs) < 2:
                continue  # duplicate structure, or overlap with training families
            seen |= structs
            fam = f"{split}-{task}-{kind}-{i:04d}"
            out.append([(orig, dict(family=fam, role="original", pair_type=kind, edit=None, gen_seed=s)),
                        (var, dict(family=fam, role="variant", pair_type=kind, edit=edit, gen_seed=s))])
            break
        else:
            raise RuntimeError(f"could not build {split}/{task}/{kind}/{i}")
    return out


def build_singles(split, task, targets, voc="train", seen=None):
    """Independent items, one per (answer, depth) target, so difficulty matches the QSD arm exactly."""
    out, seen = [], seen if seen is not None else set()
    for i, (want, depth) in enumerate(targets):
        for attempt in range(500):
            s = sd(split, task, "single", i, attempt)
            if task == "horn":
                it = g.gen_horn(s, want, voc, **({"depth_range": (depth, depth)} if depth is not None else {}))
            else:
                it = g.gen_dag(s, want, voc, **({"path_range": (depth, depth)} if depth is not None else {}))
            if it["depth"] != depth:
                continue
            if it["struct"] in seen:
                continue
            seen.add(it["struct"])
            out.append((it, dict(family=f"{split}-{task}-single-{i:04d}", role="single", pair_type="none", edit=None, gen_seed=s)))
            break
    return out


# ---------- companion generator (unseen structure, its own wording) ----------
FACT_RE = re.compile(r"^(\w+) is (not )?(\w+)\.$")
RULE_RE = re.compile(r"^If someone is (not )?(\w+) then they are (not )?(\w+)\.$")


def companion_items(n_pairs, seed):
    from qsd_generators.staged.horn_cwa_owa import generate_horn_curriculum_and_pairs
    _, pairs = generate_horn_curriculum_and_pairs(policy_mode="open_ternary", n_theories=n_pairs, seed=seed, min_depth=2, max_depth=4)
    out = []
    for k, p in enumerate(pairs):
        grp = []
        for role, side in (("original", p.original), ("variant", p.perturbed)):
            body, q = side.prompt.split(" Question: ")
            facts, rules = [], []
            for sent in re.findall(r"[^.]+\.", body):
                sent = sent.strip()
                if m := FACT_RE.match(sent):
                    facts.append(Atom(m[3], (m[1],), negated=bool(m[2])))
                elif m := RULE_RE.match(sent):
                    rules.append(Rule((Atom(m[2], ("?x",), negated=bool(m[1])),), Atom(m[4], ("?x",), negated=bool(m[3]))))
                else:
                    raise ValueError(sent)
            m = FACT_RE.match(q.split(" Answer ")[0].strip())
            query = Atom(m[3], (m[1],), negated=bool(m[2]))
            it = g._horn_item(facts, rules, query, seed, dict(attrs=[], ents=[]))
            assert it["answer"] == side.answer, (it["answer"], side.answer)  # companion label == our QSD recheck
            it["text"] = side.prompt
            grp.append((it, dict(family=f"exam-horn-companion-{k:04d}", role=role, pair_type="flip", edit={"edit": "companion_twin_chain_swap"}, gen_seed=seed, source=p.pair_id)))
        out.append(grp)
    return out


# ---------- rendering + records ----------
def to_record(item, meta, split, subset, style):
    text = item.get("text") or (g.render_horn(item, style) if item["task"] == "horn" else g.render_dag(item, style))
    prompt = [{"role": "user", "content": text}]
    completion = [{"role": "assistant", "content": item["answer"]}]
    p_ids = tok.apply_chat_template(prompt, tokenize=True, add_generation_prompt=True, return_dict=False, **KW)
    full = tok.apply_chat_template(prompt + completion, tokenize=False, **KW)
    t = trl_render({"prompt": prompt, "completion": completion, "chat_template_kwargs": KW}, tok)
    ok_render = (t["prompt"] + t["completion"] == full and t["completion"] == f"{item['answer']}<|im_end|>\n"
                 and full.count("<|startoftext|>") == 1 and full.count("<|im_start|>assistant") == 1)
    n_tok = len(tok(full, add_special_tokens=False)["input_ids"])
    rid = f"{split}:{subset}:{meta['family']}:{meta['role']}"
    model = {"id": rid, "prompt": prompt, "completion": completion, "chat_template_kwargs": KW}
    man = dict(id=rid, split=split, subset=subset, task=item["task"], operator="Cl,neg,pol" if item["task"] == "horn" else "compare(order closure)",
               family_id=meta["family"], role=meta["role"], pair_type=meta["pair_type"], transformation=meta["edit"], seed=meta["gen_seed"],
               style=style, answer=item["answer"], depth=item["depth"], structure_hash=item["struct"], symbolic=g.symbolic(item),
               verified=g.verify(item), render_ok=ok_render, prompt_tokens=len(p_ids), total_tokens=n_tok, source=meta.get("source", "generated"))
    return model, man


def flat(groups):
    return [x for grp in groups for x in grp] if groups and isinstance(groups[0], list) else groups


# ---------- build ----------
def main():
    sets = {}
    seen_train = set()
    # practice arms: same tasks, label mix and generator; QSD = contrast groups, SFT = independent items
    sets["train_qsd"] = [("horn", x, "train") for x in flat(build_groups("train", "horn", 125, 125, seen=seen_train))] + \
                        [("dag", x, "train") for x in flat(build_groups("train", "dag", 125, 125, seen=seen_train))]
    sets["train_sft"] = []
    for task in ("horn", "dag"):
        targets = sorted(((it["answer"], it["depth"]) for t, (it, _), _ in sets["train_qsd"] if t == task), key=str)
        random.Random(SEED).shuffle(targets)
        sets["train_sft"] += [(task, x, "train") for x in build_singles("train", task, targets, seen=seen_train)]
    TRAIN_STRUCTS.update(seen_train)
    seen_eval = set()
    sets["val"] = [("horn", x, "train") for x in flat(build_groups("val", "horn", 25, 25, seen=seen_eval))] + \
                  [("dag", x, "train") for x in flat(build_groups("val", "dag", 25, 25, seen=seen_eval))]
    exam = []
    exam += [("horn_in_distribution", x, "train") for x in flat(build_groups("exam", "horn", 15, 15, seen=seen_eval))]
    exam += [("horn_transfer", x, "transfer") for x in flat(build_groups("examT", "horn", 15, 15, "transfer", seen=seen_eval, depth_range=(3, 5), n_rules=(6, 9)))]
    comp = [x for x in flat(companion_items(15, 7_2026)) if x[0]["struct"] not in TRAIN_STRUCTS]
    exam += [("horn_transfer_companion", x, "companion") for x in comp]
    exam += [("dag_in_distribution", x, "train") for x in flat(build_groups("exam", "dag", 15, 15, seen=seen_eval))]
    exam += [("dag_transfer", x, "transfer") for x in flat(build_groups("examT", "dag", 22, 23, "transfer", seen=seen_eval, n_range=(9, 14), path_range=(2, 6)))]
    sets["exam"] = exam

    report = dict(seed=SEED, sets={})
    for name, rows in sets.items():
        recs = [to_record(it, meta, name, subset, style) for subset, (it, meta), style in rows]
        (OUT / "internal").mkdir(parents=True, exist_ok=True); (OUT / "manifests").mkdir(parents=True, exist_ok=True)
        with open(OUT / "internal" / f"{name}.jsonl", "w", encoding="utf-8", newline="\n") as f:
            for m, _ in recs:
                f.write(json.dumps(m, ensure_ascii=False) + "\n")
        with open(OUT / "manifests" / f"{name}.jsonl", "w", encoding="utf-8", newline="\n") as f:
            for _, m in recs:
                f.write(json.dumps(m, ensure_ascii=False) + "\n")
        mans = [m for _, m in recs]
        report["sets"][name] = dict(
            items=len(mans), by_subset=dict(collections.Counter(m["subset"] for m in mans)),
            labels={t: dict(collections.Counter(m["answer"] for m in mans if m["task"] == t)) for t in ("horn", "dag")},
            pair_types=dict(collections.Counter(m["pair_type"] for m in mans)),
            edits=dict(collections.Counter((m["transformation"] or {}).get("edit", "none") for m in mans)),
            verified=f"{sum(m['verified'] for m in mans)}/{len(mans)}", render_ok=f"{sum(m['render_ok'] for m in mans)}/{len(mans)}",
            tokens_total=sum(m["total_tokens"] for m in mans), tokens_max=max(m["total_tokens"] for m in mans),
            over_1024=sum(m["total_tokens"] > 1024 for m in mans),
            depth=dict(sorted(collections.Counter(str(m["depth"]) for m in mans).items())),
            sha256=hashlib.sha256((OUT / "internal" / f"{name}.jsonl").read_bytes()).hexdigest())
        report.setdefault("_mans", {})[name] = mans

    mans = report.pop("_mans")
    fam = {n: {m["family_id"] for m in ms} for n, ms in mans.items()}
    st = {n: {m["structure_hash"] for m in ms} for n, ms in mans.items()}
    train_st = st["train_sft"] | st["train_qsd"]
    report["checks"] = dict(
        family_overlap={f"{a}~{b}": len(fam[a] & fam[b]) for a in fam for b in fam if a < b},
        structure_overlap_train_vs_val=len(train_st & st["val"]), structure_overlap_train_vs_exam=len(train_st & st["exam"]),
        structure_overlap_val_vs_exam=len(st["val"] & st["exam"]), structure_overlap_sft_vs_qsd=len(st["train_sft"] & st["train_qsd"]),
        token_budget_sft_vs_qsd=round(report["sets"]["train_sft"]["tokens_total"] / report["sets"]["train_qsd"]["tokens_total"] - 1, 4),
        pairs_correct=_pairs_ok(mans))
    report["public"] = public_benchmark(train_st | st["val"] | st["exam"])
    (OUT / "reports").mkdir(parents=True, exist_ok=True)
    (OUT / "reports" / "p2_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    examples(mans)
    print(json.dumps(report, indent=1))


def _pairs_ok(mans):
    bad, n = [], 0
    for name, ms in mans.items():
        by = collections.defaultdict(dict)
        for m in ms:
            if m["role"] in ("original", "variant"):
                by[m["family_id"]][m["role"]] = m
        for f, d in by.items():
            n += 1
            o, v = d["original"], d["variant"]
            if (o["answer"] != v["answer"]) != (o["pair_type"] == "flip"):
                bad.append(f)
    return dict(groups=n, wrong=len(bad), examples=bad[:5])


# ---------- public benchmark ----------
PUBLIC_CFGS = ["depth-0", "depth-1", "depth-2", "depth-3", "depth-5", "depth-3ext", "birds-electricity", "NatLang", "depth-3ext-NatLang"]
STRATA = {"synthetic": ["depth-0", "depth-1", "depth-2", "depth-3", "depth-5"], "birds-electricity": ["birds-electricity"], "NatLang": ["NatLang"]}


def public_benchmark(internal_structs):
    agree, per_cfg, keys, pool = {}, {}, {}, collections.defaultdict(list)
    for cfg in PUBLIC_CFGS:
        c = collections.Counter()
        for rec in pw.iter_config(PW_ZIP, cfg):
            facts, rules = pw.parse_theory(rec)
            k = pw.theory_key(rec)
            first = k not in keys
            keys.setdefault(k, cfg)
            for qid, qtext, off, orc, qdep, q in pw.check_record(rec):
                c["questions"] += 1; c["agree"] += off == orc; c[f"label_{off}"] += 1
                if first and off == orc and not cfg.startswith("depth-3ext"):
                    pool[cfg].append(dict(id=f"{rec['id']}:{qid}", config=cfg, theory=rec["theory"], question=qtext, answer=off, qdep=qdep,
                                          theory_key=k, structure_hash=g.horn_hash(facts, rules, q)))
        per_cfg[cfg] = dict(c)
    # tasksource copy: same questions per config?
    ts = collections.Counter(r for f in sorted(glob.glob("data/raw/proofwriter/data/test-*.parquet")) for r in pq.read_table(f, columns=["config"]).column("config").to_pylist())
    # RuleTaker-d3-70k reformatted copy: how many of its contexts are ProofWriter test theories?
    rt = [r["question"] for f in sorted(glob.glob("data/raw/ruletaker/data/*.parquet")) for r in pq.read_table(f).to_pylist()]
    rt_keys = [hashlib.sha256("|".join(sorted(pw.norm(s) + "" for s in re.findall(r"[^.]+\.", q.split("Context:")[1].split("Statement:")[0]))).encode()).hexdigest()[:20] for q in rt]
    rng, sample = random.Random(SEED), []
    quota = {"synthetic": 100, "birds-electricity": 50, "NatLang": 50}  # per label
    for stratum, cfgs in STRATA.items():
        cand = [x for c in cfgs for x in pool[c] if x["structure_hash"] not in internal_structs]
        rng.shuffle(cand)
        for lab in ("True", "False", "Unknown"):
            sample += [dict(x, stratum=stratum) for x in [y for y in cand if y["answer"] == lab][: quota[stratum]]]
    pub = OUT / "public"; pub.mkdir(parents=True, exist_ok=True)
    with open(pub / "proofwriter_owa_benchmark.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for x in sample:
            text = f"{x['theory']}\nStatement: {x['question']}\n{g.HORN_ASK['train']}"
            f.write(json.dumps({"id": x["id"], "prompt": [{"role": "user", "content": text}], "completion": [{"role": "assistant", "content": x["answer"]}],
                                "chat_template_kwargs": KW}, ensure_ascii=False) + "\n")
    with open(pub / "public_proofwriter_manifest.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for x in sample:
            f.write(json.dumps({k: x[k] for k in ("id", "config", "stratum", "answer", "qdep", "theory_key", "structure_hash")}) + "\n")
    return dict(per_config=per_cfg, tasksource_rows_per_config=dict(ts), unique_theories=len(keys),
                ruletaker_d3_rows=len(rt), ruletaker_rows_whose_context_is_a_pw_test_theory=sum(k in keys for k in rt_keys),
                sample={f"{s}/{a}": n for (s, a), n in collections.Counter((x["stratum"], x["answer"]) for x in sample).items()},
                sample_total=len(sample), sample_structure_overlap_with_internal=sum(x["structure_hash"] in internal_structs for x in sample))


# ---------- plain-English examples ----------
def examples(mans):
    lines = ["# P2 examples (5 per category)\n", "Each pair: the original question, the changed question, and the QSD-checked answers.\n"]
    rec = {}
    for name in mans:
        for line in open(OUT / "internal" / f"{name}.jsonl", encoding="utf-8"):
            r = json.loads(line); rec[r["id"]] = r["prompt"][0]["content"]
    def pair_block(ms, title, kind):
        by = collections.defaultdict(dict)
        for m in ms:
            if m["pair_type"] == kind:
                by[m["family_id"]][m["role"]] = m
        lines.append(f"\n## {title}\n")
        for f, d in list(by.items())[:5]:
            o, v = d["original"], d["variant"]
            lines.append(f"**{f}** — change: `{v['transformation']}`\n\n- Original ({o['answer']}):\n\n```\n{rec[o['id']]}\n```\n- Changed ({v['answer']}):\n\n```\n{rec[v['id']]}\n```\n")
    q, e = mans["train_qsd"], mans["exam"]
    pair_block([m for m in q if m["task"] == "horn"], "Rule reasoning: answer must change (FLIP)", "flip")
    pair_block([m for m in q if m["task"] == "horn"], "Rule reasoning: answer must stay (HOLD)", "hold")
    pair_block([m for m in q if m["task"] == "dag"], "Prerequisite order: answer must change (FLIP)", "flip")
    pair_block([m for m in q if m["task"] == "dag"], "Prerequisite order: answer must stay (HOLD)", "hold")
    pair_block([m for m in e if m["subset"] == "horn_transfer"], "Exam transfer, rule reasoning (new words, new wording, deeper)", "flip")
    pair_block([m for m in e if m["subset"] == "horn_transfer_companion"], "Exam transfer, rule reasoning (companion generator's structure and wording)", "flip")
    pair_block([m for m in e if m["subset"] == "dag_transfer"], "Exam transfer, prerequisite order (new words, reversed wording, bigger graphs)", "flip")
    (OUT / "reports" / "p2_examples.md").write_text("\n".join(lines), encoding="utf-8")
    pub = ["# Public benchmark examples: ProofWriter (separate, never trained on; local only, licence unverified)\n"]
    for line in list(open(OUT / "public" / "proofwriter_owa_benchmark.jsonl", encoding="utf-8"))[:: 120][:5]:
        r = json.loads(line)
        pub.append(f"**{r['id']}** — answer {r['completion'][0]['content']}\n\n```\n{r['prompt'][0]['content'][:900]}\n```\n")
    (OUT / "public" / "p2_public_examples.md").write_text("\n".join(pub), encoding="utf-8")


if __name__ == "__main__":
    main()
