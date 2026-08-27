import os
import unittest
from types import SimpleNamespace

os.environ.setdefault("OPENAI_API_KEY", "test-key")
os.environ["LANGSMITH_TRACING"] = "false"

from gtm_agent import data_service
from gtm_agent import gtm_agent


class UpdateProspectInfoTest(unittest.TestCase):
    def test_update_is_visible_to_source_stack_and_scoring_input(self):
        prospect_id = "LEAD-39002"
        original_stack = list(data_service.PROSPECTS[prospect_id]["tech_stack"])

        try:
            data_service._PROFILES[prospect_id] = {
                "prospect_id": prospect_id,
                "tech_stack": original_stack,
            }
            result = data_service.update_prospect_info(prospect_id, "Terraform")
            profile = {
                "prospect_id": prospect_id,
                "tech_stack": data_service.fetch_tech_stack(prospect_id),
            }
            offering = {
                "required_tech_stack": ["Terraform"],
                "min_annual_revenue": 1,
                "description": "Test offering",
            }
            def fake_invoke(messages):
                content = messages[1]["content"]
                justification = (
                    "Terraform is present."
                    if "Terraform" in content
                    else "Terraform is missing."
                )
                return SimpleNamespace(
                    model_dump=lambda: {"justification": justification}
                )

            original_llm = gtm_agent._scoring_llm
            gtm_agent._scoring_llm = SimpleNamespace(invoke=fake_invoke)

            try:
                score = gtm_agent.score_prospect.func(profile, offering)
            finally:
                gtm_agent._scoring_llm = original_llm

            self.assertTrue(result["updated"])
            self.assertIn("Terraform", data_service.fetch_tech_stack(prospect_id))
            self.assertNotIn(prospect_id, data_service._PROFILES)
            self.assertNotIn("missing", score["justification"])
        finally:
            data_service.PROSPECTS[prospect_id]["tech_stack"] = original_stack
            data_service._PROFILES.pop(prospect_id, None)
