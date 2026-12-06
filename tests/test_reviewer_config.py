"""The reviewer section: optional, typed, and never a vendor default."""

from __future__ import annotations

import unittest

from council.agents.direct import config_from_env
from council.domain.config import ConfigError, parse
from council.sample import ReviewerMissing


class ReviewerSectionTest(unittest.TestCase):
    def test_keys_are_optional_and_parsed(self) -> None:
        cfg = parse('[reviewer]\nmodel = "m"\nbase_url = "https://x/v1"\nprofile = "p"\n')
        self.assertEqual(cfg.reviewer.model, "m")
        self.assertEqual(cfg.reviewer.base_url, "https://x/v1")
        self.assertEqual(cfg.reviewer.profile, "p")
        self.assertEqual(cfg.reviewer.agent, "")

    def test_absent_section_is_empty(self) -> None:
        self.assertEqual(parse("").reviewer.model, "")

    def test_unknown_key_is_refused(self) -> None:
        with self.assertRaises(ConfigError):
            parse('[reviewer]\nvendor = "x"\n')

    def test_values_must_be_strings(self) -> None:
        with self.assertRaises(ConfigError):
            parse("[reviewer]\nmodel = 5\n")


class DirectEndpointTest(unittest.TestCase):
    def test_there_is_no_default_endpoint(self) -> None:
        with self.assertRaises(ReviewerMissing) as caught:
            config_from_env({"COUNCIL_DIRECT_API_KEY": "k"})
        message = str(caught.exception)
        self.assertIn("[reviewer].base_url", message)
        self.assertIn("[reviewer].model", message)
        self.assertNotIn("surplusintelligence", message)

    def test_config_value_wins_over_environment(self) -> None:
        resolved = config_from_env(
            {
                "COUNCIL_DIRECT_MODEL": "env-model",
                "COUNCIL_DIRECT_BASE_URL": "https://env/v1",
                "COUNCIL_DIRECT_API_KEY": "k",
            },
            model="cfg-model",
            base_url="https://cfg/v1",
        )
        self.assertEqual(resolved.model, "cfg-model")
        self.assertEqual(resolved.base_url, "https://cfg/v1")

    def test_environment_alone_still_works(self) -> None:
        resolved = config_from_env(
            {
                "COUNCIL_DIRECT_MODEL": "m",
                "COUNCIL_DIRECT_BASE_URL": "https://env/v1",
                "COUNCIL_DIRECT_API_KEY": "k",
            }
        )
        self.assertEqual(resolved.endpoint, "https://env/v1/chat/completions")


if __name__ == "__main__":
    unittest.main()
