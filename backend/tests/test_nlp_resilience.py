import pytest
import time
from unittest import mock

from backend.services.nlp import RemoteSentencizer, MockDoc
from backend.services.reranker import FastEmbedReranker


def test_remote_sentencizer_cooldown_on_failure():
    sentencizer = RemoteSentencizer()
    RemoteSentencizer._remote_failed_until = 0.0

    # Mock remote failure
    with mock.patch("backend.services.remote_ai_client.generate_remote_sentence_split", side_effect=Exception("Connection timed out")):
        doc = sentencizer("First sentence. Second sentence.")
        # Must fall back gracefully to local regex
        assert len(doc.sents) == 2
        assert doc.sents[0].text == "First sentence."
        # Cooldown must be set in the future
        assert RemoteSentencizer._remote_failed_until > time.time()

    # Next call during cooldown must NOT invoke remote AI client at all
    with mock.patch("backend.services.remote_ai_client.generate_remote_sentence_split") as mock_remote:
        doc2 = sentencizer("Another sentence. Yet another.")
        assert len(doc2.sents) == 2
        mock_remote.assert_not_called()


@pytest.mark.anyio
async def test_reranker_missing_fastembed_fallback():
    reranker = FastEmbedReranker()
    reranker._fastembed_available = None

    candidates = [
        {"id": 1, "title": "Note 1", "summary": "Summary 1"},
        {"id": 2, "title": "Note 2", "summary": "Summary 2"},
    ]

    # Emulate fastembed missing
    with mock.patch.object(reranker, "_get_model", side_effect=ImportError("No module named 'fastembed'")), \
         mock.patch("backend.services.reranker.settings.ENABLE_RERANKING", True), \
         mock.patch("backend.services.reranker.settings.RERANKER_PROVIDER", "local"):
        results = await reranker.rerank("test query", candidates)
        assert len(results) == 2
        assert reranker._fastembed_available is False

    # Second call should bypass _get_model completely
    with mock.patch.object(reranker, "_get_model") as mock_model, \
         mock.patch("backend.services.reranker.settings.ENABLE_RERANKING", True), \
         mock.patch("backend.services.reranker.settings.RERANKER_PROVIDER", "local"):
        results2 = await reranker.rerank("test query 2", candidates)
        assert len(results2) == 2
        mock_model.assert_not_called()
