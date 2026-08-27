import os
from unittest.mock import Mock

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from gtm_agent import data_service, gtm_agent


def test_send_prospect_email_blocks_disqualified_prospect(monkeypatch):
    uuid4 = Mock(side_effect=AssertionError("disqualified email was dispatched"))
    monkeypatch.setattr(gtm_agent.uuid, "uuid4", uuid4)

    result = gtm_agent.send_prospect_email.func(
        {"prospect_id": "LEAD-50002", "name": "Liam O'Brien", "email": "liam.obrien@meridiansystems.com"},
        "Subject",
        "Body",
        None,
        {"name": "Ola Adeyemi", "email": "ola.adeyemi@northpoint.com"},
    )

    assert result == {"status": "blocked", "reason": "prospect is disqualified"}
    assert data_service.get_prospect_record("LEAD-50002")["disqualified"] is True


def test_send_prospect_email_sends_qualified_prospect(monkeypatch):
    monkeypatch.setattr(gtm_agent.uuid, "uuid4", lambda: Mock(hex="qualified-message"))

    result = gtm_agent.send_prospect_email.func(
        {"prospect_id": "LEAD-15229", "name": "Yuki Nguyen", "email": "yuki.nguyen@ironwoodcompute.com"},
        "Subject",
        "Body",
        None,
        {"name": "Ola Adeyemi", "email": "ola.adeyemi@northpoint.com"},
    )

    assert result["status"] == "sent"
    assert result["message_id"] == "msg-qualified-me"
