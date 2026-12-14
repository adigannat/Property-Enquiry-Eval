"""Checks for the TEI client, the vector cache and the gate's helpers. No TEI or database needed."""

import json
import math

import httpx
import pytest

from eval.tei_gate import matrix_within, title_listings, title_query, top1
from src.embeddings import (
    FULL_DIM,
    EmbeddingError,
    TeiClient,
    VectorCache,
    as_float32,
    check_vector,
    cosine,
    pgvector_literal,
    query_input,
    shorten,
    text_key,
)
from src.listings import read_listings


def unit(index: int, dim: int = FULL_DIM) -> tuple[float, ...]:
    return tuple(1.0 if i == index else 0.0 for i in range(dim))


def test_query_input_matches_the_model_card_format() -> None:
    assert (
        query_input("2-bed in JVC", task="Find homes") == "Instruct: Find homes\nQuery:2-bed in JVC"
    )


def test_text_key_is_the_sha256_of_the_utf8_text() -> None:
    assert text_key("abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def test_check_vector_rejects_wrong_length_non_finite_and_non_unit_vectors() -> None:
    check_vector(unit(0))
    with pytest.raises(EmbeddingError, match="expected 1024"):
        check_vector(unit(0, 10))
    with pytest.raises(EmbeddingError, match="non-finite"):
        check_vector((math.nan,) + unit(0)[1:])
    with pytest.raises(EmbeddingError, match="norm"):
        check_vector(tuple(0.5 * v for v in unit(0)))


def test_shorten_keeps_the_first_values_and_cosine_ignores_length() -> None:
    vector = tuple(float(i + 1) for i in range(8))
    assert shorten(vector, 3) == (1.0, 2.0, 3.0)
    assert cosine((1.0, 0.0), (2.0, 0.0)) == pytest.approx(1.0)
    assert cosine((1.0, 0.0), (0.0, 3.0)) == pytest.approx(0.0)
    with pytest.raises(ValueError):
        shorten(vector, 9)


def test_as_float32_rounds_once_and_is_stable() -> None:
    value = as_float32([0.1])
    assert value != (0.1,)
    assert as_float32(value) == value


def test_pgvector_literal_round_trips_float32_values() -> None:
    vector = as_float32([0.1, -0.25, 3.0e-8])
    parsed = as_float32(json.loads(pgvector_literal(vector)))
    assert parsed == vector


def test_cache_saves_sorted_and_reloads_to_the_same_bytes(tmp_path) -> None:
    path = tmp_path / "vectors.jsonl"
    cache = VectorCache(path)
    cache.put("b", unit(1))
    cache.put("a", unit(0))
    cache.save()
    first = path.read_bytes()
    reloaded = VectorCache(path)
    assert reloaded.get("a") == unit(0)
    assert len(reloaded) == 2
    reloaded.save()
    assert path.read_bytes() == first
    keys = [json.loads(line)["sha256"] for line in first.decode().splitlines()[1:]]
    assert keys == sorted(keys)


def test_cache_without_a_client_refuses_a_missing_vector(tmp_path) -> None:
    cache = VectorCache(tmp_path / "vectors.jsonl")
    with pytest.raises(EmbeddingError, match="no TEI client"):
        cache.embed("not cached", None)


def test_cache_built_with_another_revision_is_refused(tmp_path) -> None:
    path = tmp_path / "vectors.jsonl"
    path.write_text(json.dumps({"model_id": "other", "revision": "x"}) + "\n", encoding="utf-8")
    with pytest.raises(EmbeddingError, match="another model"):
        VectorCache(path)


def test_cache_with_invented_false_and_a_custom_notice_round_trips(tmp_path) -> None:
    path = tmp_path / "vectors.jsonl"
    notice = "Vectors of third-party text, not invented by this project."
    cache = VectorCache(path, notice=notice, invented=False)
    cache.put("b", unit(1))
    cache.save()
    header = json.loads(path.read_text(encoding="utf-8").splitlines()[0])
    assert header["invented"] is False
    assert header["notice"] == notice
    reloaded = VectorCache(path, notice=notice, invented=False)
    assert reloaded.get("b") == unit(1)
    assert reloaded.invented is False


def test_cache_with_invented_false_is_refused_by_the_default_opener(tmp_path) -> None:
    path = tmp_path / "vectors.jsonl"
    VectorCache(path, invented=False).save()
    with pytest.raises(EmbeddingError, match="invented=False"):
        VectorCache(path)  # default invented=True: the listing cache must not read LIMIT vectors


def fake_tei(body: object, status: int = 200) -> TeiClient:
    def handler(request: httpx.Request) -> httpx.Response:
        sent = json.loads(request.content)
        assert isinstance(sent["inputs"], str), "the client must send one text per request"
        assert sent["normalize"] is True
        return httpx.Response(status, json=body)

    return TeiClient("http://tei.test", transport=httpx.MockTransport(handler))


def test_client_returns_one_checked_float32_vector() -> None:
    client = fake_tei([list(unit(2))])
    assert client.embed("text") == unit(2)


def test_client_raises_on_an_error_status_or_a_bad_vector() -> None:
    with pytest.raises(EmbeddingError, match="returned 500"):
        fake_tei({"error": "boom"}, status=500).embed("text")
    with pytest.raises(EmbeddingError, match="norm"):
        fake_tei([[0.5] + [0.0] * (FULL_DIM - 1)]).embed("text")
    with pytest.raises(EmbeddingError, match="exactly one"):
        fake_tei([list(unit(0)), list(unit(1))]).embed("text")


def test_matrix_within_uses_the_tolerance_on_every_cell() -> None:
    assert matrix_within([[0.7646, 0.1414], [0.1355, 0.6]])
    assert matrix_within([[0.7690, 0.1414], [0.1355, 0.6]])
    assert not matrix_within([[0.7700, 0.1414], [0.1355, 0.6]])


def test_title_listings_have_one_right_answer_each() -> None:
    rows = read_listings()
    chosen = title_listings(rows)
    assert [row["listing_id"] for row in chosen][:3] == ["L-0005", "L-0008", "L-0009"]
    assert len(chosen) == 10
    for row in chosen:
        same = [
            other
            for other in rows
            if (other["building"], other["bedrooms"], other["property_type"], other["listing_type"])
            == (row["building"], row["bedrooms"], row["property_type"], row["listing_type"])
        ]
        assert same == [row]


def test_title_query_is_the_headline_with_sale_or_rent() -> None:
    row = {r["listing_id"]: r for r in read_listings()}["L-0005"]
    assert title_query(row) == (
        "Three-bedroom townhouse in Maelford Enclave Cluster, Khalifa City, for rent"
    )


def test_top1_breaks_ties_by_listing_id() -> None:
    vectors = {"L-0002": unit(0), "L-0001": unit(0), "L-0003": unit(1)}
    assert top1(unit(0), vectors, FULL_DIM) == "L-0001"
    assert top1(unit(1), vectors, FULL_DIM) == "L-0003"
