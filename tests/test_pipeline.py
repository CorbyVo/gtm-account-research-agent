from gtm_agent.digest import to_slack_format
from gtm_agent.merge import merge_records


def test_slack_format():
    result = to_slack_format("# Title\n**Bold** text")
    assert result == "*Title*\n*Bold* text"


def test_merge_joins_by_domain():
    ranked = [{"domain": "a.de", "score": "90"}]
    research = [
        {"domain": "b.de", "country": "Austria"},
        {"domain": "a.de", "country": "Germany"},
    ]

    merged = merge_records(ranked, research)

    assert len(merged) == 1
    assert merged[0]["score"] == "90"
    assert merged[0]["country"] == "Germany"