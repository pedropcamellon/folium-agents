import json
import logging

import httpx
import pytest

from folium_agents.core.diagnostics import diagnostic


@pytest.mark.parametrize(
    ("message", "code"),
    [
        (
            (
                "The model returned chart evidence without citing a source; "
                "no answer was produced."
            ),
            "citations_missing",
        ),
        (
            "Authorized Epic patient did not match selected context.",
            "oauth_patient_mismatch",
        ),
    ],
)
def test_known_failures_log_safe_codes(
    caplog: pytest.LogCaptureFixture, message: str, code: str
) -> None:
    with caplog.at_level(logging.WARNING, logger="uvicorn.error"):
        diagnostic("chat.model_or_validation_failed", error=ValueError(message))

    fields = json.loads(caplog.records[-1].message)
    assert fields["failure_code"] == code
    assert fields["error_type"] == "ValueError"
    assert message not in caplog.text


def test_unknown_failure_text_is_not_logged(
    caplog: pytest.LogCaptureFixture,
) -> None:
    sensitive_text = "synthetic-token-and-chart-content"
    with caplog.at_level(logging.WARNING, logger="uvicorn.error"):
        diagnostic("chat.model_or_validation_failed", error=ValueError(sensitive_text))

    fields = json.loads(caplog.records[-1].message)
    assert "failure_code" not in fields
    assert fields["error_type"] == "ValueError"
    assert sensitive_text not in caplog.text


@pytest.mark.parametrize("provider_code", ["invalid_grant", "sensitive-provider-text"])
def test_ehr_launch_oauth_error_logs_only_allowlisted_code(
    caplog: pytest.LogCaptureFixture, provider_code: str
) -> None:
    request = httpx.Request("POST", "https://example.test/token")
    response = httpx.Response(
        400,
        json={"error": provider_code, "error_description": "sensitive-description"},
        request=request,
    )
    error = httpx.HTTPStatusError(
        "sensitive-message", request=request, response=response
    )
    with caplog.at_level(logging.WARNING, logger="uvicorn.error"):
        diagnostic("oauth.ehr_launch_exchange_failed", error=error)
    fields = json.loads(caplog.records[-1].message)
    assert fields.get("oauth_error") == (
        "invalid_grant" if provider_code == "invalid_grant" else None
    )
    assert "sensitive-description" not in caplog.text
    assert "sensitive-message" not in caplog.text
    assert "sensitive-provider-text" not in caplog.text


def test_provider_issue_details_are_allowlisted_and_text_is_not_logged(
    caplog: pytest.LogCaptureFixture,
) -> None:
    class ProviderFailure(ValueError):
        provider_issue_codes = ("required", "patient-specific-detail")
        provider_issue_severities = ("error", "patient-specific-detail")

    provider_text = "More demographics are required for synthetic patient."
    error = ValueError("Safe patient search rejection.")
    error.__cause__ = ProviderFailure(provider_text)

    with caplog.at_level(logging.WARNING, logger="uvicorn.error"):
        diagnostic("fhir.patient_search_rejected", error=error)

    fields = json.loads(caplog.records[-1].message)
    assert fields["provider_issue_codes"] == ["required"]
    assert fields["provider_issue_severities"] == ["error"]
    assert provider_text not in caplog.text
    assert "patient-specific-detail" not in caplog.text
