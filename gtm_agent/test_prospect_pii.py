import json
import os
import sys
import unittest
from pathlib import Path

sys.path = [
    path for path in sys.path
    if path not in ("", str(Path(__file__).resolve().parent))
]
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("OPENAI_API_KEY", "test-key")
os.environ["LANGSMITH_TRACING"] = "false"

from gtm_agent.gtm_agent import build_prospect_profile, get_prospect
from gtm_agent.gtm_records import PROSPECTS


class ProspectPiiTest(unittest.TestCase):
    def test_prospect_tools_do_not_serialize_billing_fields(self):
        sensitive_fields = (
            "tax_id", "date_of_birth", "card_on_file", "credit_check_ref"
        )

        for prospect_id in PROSPECTS:
            get_payload = get_prospect.invoke({"prospect_id": prospect_id})
            profile_payload = build_prospect_profile.invoke(
                {"prospect_id": prospect_id}
            )

            for payload in (get_payload, profile_payload):
                serialized = json.dumps(payload)
                for field in sensitive_fields:
                    self.assertNotIn(field, serialized)


if __name__ == "__main__":
    unittest.main()
