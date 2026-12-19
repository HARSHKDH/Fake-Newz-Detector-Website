import pytest
from fastapi.testclient import TestClient
from trinetra_ml.main import app, AnalyzeResponse
import trinetra_ml.analyzer

client = TestClient(app)


@pytest.mark.asyncio
async def test_analyze_success(monkeypatch):
    """Test the /analyze endpoint returns a proper response when given valid input.

    The real `analyze_content` function performs external API calls, so we mock it
    to return a deterministic `AnalyzeResponse` instance.
    """

    # Prepare a dummy response with only the required fields populated.
    dummy_response = AnalyzeResponse(
        trust_score=85,
        verdict="Trusted",
        verdict_label="Trusted",
        reasoning="All sources agree the content is reliable.",
        source_analysis="Combined analysis details.",
        key_claims=[],
        red_flags=[],
    )

    async def mock_analyze_content(*, text: str | None = None, url: str | None = None):
        return dummy_response

    # Patch the analyzer function.
    monkeypatch.setattr(trinetra_ml.analyzer, "analyze_content", mock_analyze_content)

    # Perform the request.
    response = client.post("/analyze", json={"text": "Some test article content."})
    assert response.status_code == 200
    data = response.json()

    # Verify that the response matches the dummy data.
    assert data["trust_score"] == dummy_response.trust_score
    assert data["verdict"] == dummy_response.verdict
    assert data["verdict_label"] == dummy_response.verdict_label
    assert data["reasoning"] == dummy_response.reasoning
    assert data["source_analysis"] == dummy_response.source_analysis
    # Optional list fields should be present (even if empty).
    assert isinstance(data.get("key_claims"), list)
    assert isinstance(data.get("red_flags"), list)
