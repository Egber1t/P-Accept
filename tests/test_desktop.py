import json


import pymupdf
import pytest

import desktop
from p_accept_desktop.evaluators.desktop_adapter import read_json, validate, write_json


def make_pdf(path, i):
    word = "kernel matrix entropy adaptive spectral local global transfer embedding sparse inference".split()[i]
    with pymupdf.open() as doc:
        for j in range(8):
            page = doc.new_page()
            page.insert_text((60, 100), f"Efficient attention for graph learning method {word}\n"
                             f"Abstract\nGraph neural networks and sparse attention for graph classification.\n"
                             f"1 Introduction\nGraph learning experiments with variant {word} and seed {j}.\n"
                             + (f"Graph attention classification experiments with feature {word} {word} on {word}.\n" * 18))
        doc.save(path)


def response(req):
    kind = req["kind"]
    if kind == "dossier":
        fields = ("research_area novelty_and_delta_audit methodology_and_soundness_audit "
                  "full_evaluation_and_visual_audit writing_and_presentation_audit "
                  "fatal_flaw_reason champion_reason")
        return dict(dict.fromkeys(fields.split(), req["task_id"]), fatal_flaw_severity="minor",
                    champion_strength="solid", key_strengths=["fixture"], key_weaknesses_and_gaps=["fixture"])
    if kind == "pairwise":
        return dict(winner="A", margin_A_minus_B=1, advocate_A="a", advocate_B="b",
                    skeptic_A="a", skeptic_B="b", verdict_reason="fixture")
    ids = req["ids"]
    result = dict(ranking=ids)
    if kind == "overall":
        result.update(relative_scores=dict.fromkeys(ids, 6), brief_rationales=dict.fromkeys(ids, "fixture"))
    return result


def test_roundtrip(tmp_path, monkeypatch):
    def forbidden(*a, **kw):
        pytest.fail("Model or download attempted")
    monkeypatch.setattr("p_accept_desktop.cli.create_evaluator", forbidden)
    monkeypatch.setattr("p_accept_desktop.fetchers.datasets.fetch_venue_references", forbidden)
    monkeypatch.setattr("p_accept_desktop.pdf_report._find_chrome_binary", lambda: None)
    root = tmp_path / "评估 1"
    refs = tmp_path / "refs"
    refs.mkdir()
    pdf = tmp_path / "private.pdf"
    make_pdf(pdf, 0)
    for i in range(1, 11):
        make_pdf(refs / f"ref{i}.pdf", i)
    assert desktop.main(["start", str(root), str(pdf), "ICLR", "2026", "--refs", str(refs)]) == 0
    for count in [11, 3, 15, 6]:
        status = read_json(root / "status.json")
        assert len(status["pending"]) == count, status
        for task in status["pending"]:
            folder = root / "tasks" / task["task_id"]
            req = read_json(folder / "request.json")
            assert "private.pdf" not in json.dumps(req)
            if count == 11:
                assert req["images"] and all((folder / p).exists() for p in req["images"])
            write_json(folder / "response.json", dict(task_id=req["task_id"], result=response(req)))
        if count == 11:
            write_json(folder / "response.json", dict(task_id="wrong"))
            desktop.run(root)
            pending = read_json(root / "status.json")["pending"]
            assert len(pending) == 1 and pending[0]["error"] == "Wrong task_id"
            write_json(folder / "response.json", dict(task_id=req["task_id"], result=response(req)))
        assert desktop.run(root) == 0
    assert read_json(root / "status.json") == dict(state="complete", completed=35, pending=[])
    assert read_json(root / "report.json")["protocol_audit"]["offline_isolated"] is None
    assert "STANDARD PROTOCOL VERIFIED" not in (root / "report.md").read_text(encoding="utf8")
    with pymupdf.open(root / "report.pdf") as doc:
        assert len(doc) >= 2


def test_reject_bad_answers():
    with pytest.raises(ValueError, match="ranking"):
        validate("dimension", {"ranking": ["a", "a"]}, ["a", "b"])
    with pytest.raises(ValueError, match="winner"):
        validate("pairwise", dict(winner="B", margin_A_minus_B=2), [])



def test_missing_references(tmp_path, monkeypatch):
    attempts = []
    def unavailable(**kwargs):
        attempts.append(1)
        raise OSError("fixture offline")
    monkeypatch.setattr("p_accept_desktop.fetchers.datasets.fetch_venue_references", unavailable)
    pdf = tmp_path / "graph.pdf"
    make_pdf(pdf, 0)
    root = tmp_path / "run"
    assert desktop.main(["start", str(root), str(pdf), "ICLR", "2026"]) == 2
    listing = (root / "SUGGESTED_PAPERS_TO_DOWNLOAD.md").read_text(encoding="utf8")
    assert "https://" in listing and "0/10" in listing
    (root / "refs_ICLR_2025" / "broken.pdf").write_bytes(b"not a pdf")
    assert desktop.main(["resume", str(root)]) == 2
    assert attempts == [1]
    assert read_json(root / "status.json")["state"] == "needs_references"
    for i in range(1, 11):
        make_pdf(root / "refs_ICLR_2025" / f"manual{i}.pdf", i)
    assert desktop.main(["resume", str(root)]) == 0
    status = read_json(root / "status.json")
    assert status["state"] == "needs_reviews" and len(status["pending"]) == 11
    assert len(attempts) == 1



def test_local_catalog_does_not_substitute_previous_year():
    from p_accept_desktop.evaluators.desktop_adapter import DesktopEvaluator
    assert DesktopEvaluator(".", local_only=True).suggest("ICLR", 2099, topic="graph learning") == []
