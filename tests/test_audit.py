from copy import deepcopy

from audit.hash_chain import build_hash_chain, verify_hash_chain


def events():
    return [
        {"stage": "validation", "status": "completed", "detail": "ok"},
        {"stage": "service", "status": "warning", "detail": "review"},
        {"stage": "aggregation", "status": "completed", "detail": "done"},
    ]


def test_hash_chain_verifies():
    assert verify_hash_chain(build_hash_chain(events()))


def test_hash_chain_has_genesis_previous_hash():
    chain = build_hash_chain(events())
    assert chain[0]["previous_hash"] == "0" * 64


def test_hash_chain_links_events():
    chain = build_hash_chain(events())
    assert chain[1]["previous_hash"] == chain[0]["event_hash"]


def test_tampered_detail_invalidates_chain():
    chain = build_hash_chain(events())
    tampered = deepcopy(chain)
    tampered[1]["detail"] = "altered"
    assert not verify_hash_chain(tampered)


def test_tampered_previous_hash_invalidates_chain():
    chain = build_hash_chain(events())
    chain[2]["previous_hash"] = "x" * 64
    assert not verify_hash_chain(chain)
