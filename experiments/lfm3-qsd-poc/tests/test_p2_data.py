"""Minimal P2 checks: generator edits are oracle-correct; ProofWriter labels match QSD; saved files recheck from their JSON."""
import collections, json, pathlib, random, sys
import pytest
from qsd import Atom, Rule

HERE = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "data"))
import qsdgen as g  # noqa: E402
import public_pw as pw  # noqa: E402

OUT = HERE / "data" / "out"
ZIP = HERE / "data" / "raw" / "proofwriter-official" / "proofwriter-dataset-V2020.12.3.zip"


def test_flip_and_hold_edits_are_oracle_correct():
    made = 0
    for s in range(12):
        rng = random.Random(s)
        for want, kind in (("True", "flip"), ("Unknown", "flip"), ("False", "hold")):
            it = g.gen_horn(s, want)
            res = g.horn_variant(it, kind, rng)  # None = no valid edit; the builder then draws another item
            if res:
                made += 1
                assert g.verify(res[0]) and (res[0]["answer"] != it["answer"]) == (kind == "flip")
        res = g.dag_variant(g.gen_dag(s, "Yes"), "flip", rng)
        if res:
            made += 1
            assert g.verify(res[0]) and res[0]["answer"] == "No"
    assert made >= 30


@pytest.mark.skipif(not ZIP.exists(), reason="official ProofWriter zip not downloaded")
def test_proofwriter_labels_match_qsd():
    n = 0
    for i, rec in enumerate(pw.iter_config(ZIP, "depth-5")):
        for _, _, off, orc, _, _ in pw.check_record(rec):
            assert off == orc
            n += 1
        if i == 50:
            break
    assert n > 1000


@pytest.mark.skipif(not (OUT / "manifests" / "exam.jsonl").exists(), reason="run data/build.py first")
def test_saved_sets_recheck_and_do_not_overlap():
    A = lambda a: Atom(a[0], tuple(a[1]), negated=a[2])
    fams, structs = {}, {}
    for name in ("train_sft", "train_qsd", "val", "exam"):
        ms = [json.loads(l) for l in open(OUT / "manifests" / f"{name}.jsonl", encoding="utf-8")]
        texts = [json.loads(l) for l in open(OUT / "internal" / f"{name}.jsonl", encoding="utf-8")]
        assert [m["id"] for m in ms] == [t["id"] for t in texts]
        for m, t in zip(ms, texts):
            sym = m["symbolic"]
            if m["task"] == "horn":
                item = dict(task="horn", facts=[A(f) for f in sym["facts"]], rules=[Rule(tuple(A(p) for p in r[0]), A(r[1])) for r in sym["rules"]], query=A(sym["query"]))
            else:
                item = dict(task="dag", edges=[tuple(e) for e in sym["edges"]], query=tuple(sym["query"]))
            item["answer"] = m["answer"]
            assert g.verify(item) and t["completion"][0]["content"] == m["answer"]
        fams[name] = {m["family_id"] for m in ms}
        structs[name] = {m["structure_hash"] for m in ms}
    train = structs["train_sft"] | structs["train_qsd"]
    assert not (train & structs["val"]) and not (train & structs["exam"]) and not (structs["val"] & structs["exam"])
    assert all(not (fams[a] & fams[b]) for a in fams for b in fams if a < b)
