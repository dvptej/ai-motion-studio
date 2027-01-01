import importlib.util
import pathlib
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("preflight", pathlib.Path(__file__).parents[1] / "pipelines/monid-preflight.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class TestPreflight(unittest.TestCase):
    def test_planned_four_clips(self):
        jobs = [{"count": 2, "estimated_usd_per_clip": ".21"}, {"count": 1, "estimated_usd_per_clip": ".125"}, {"count": 1, "estimated_usd_per_clip": ".20"}]
        result = m.plan("1", jobs, True)
        self.assertEqual(result["estimated_usd"], "0.745")
        self.assertTrue(result["within_estimate"])
        self.assertFalse(result["execution_authorized"])
    def test_excess_is_rejected(self):
        self.assertFalse(m.plan("99", [{"count": 4, "estimated_usd_per_clip": ".25"}])["within_estimate"])
    def test_insufficient_balance(self):
        self.assertFalse(m.plan("0.20", [{"count": 1, "estimated_usd_per_clip": ".21"}])["within_estimate"])
    def test_invalid_money(self):
        for value in ["NaN", "Infinity", "-1", True, None]:
            with self.subTest(value=value), self.assertRaises(m.Blocked):
                m.usd(value)
    def test_invalid_clip_count(self):
        for value in [0, -1, 5, True, 1.5]:
            with self.subTest(value=value), self.assertRaises(m.Blocked):
                m.plan("1", [{"count": value, "estimated_usd_per_clip": ".1"}])
    def test_reject_paid_route(self):
        with self.assertRaises(m.Blocked):
            m.request("/v1/run", {})
    def test_reject_topup(self):
        with self.assertRaises(m.Blocked):
            m.request("/v1/wallet/topup", {})
    def test_reject_wrong_method(self):
        with self.assertRaises(m.Blocked):
            m.request("/v1/wallet/balance", {})
    def test_reject_injected_poll_path(self):
        with self.assertRaises(m.Blocked):
            m.request("/v1/runs/../../run")
    def test_no_key(self):
        with patch.dict(m.os.environ, {}, clear=True), self.assertRaises(m.Blocked):
            m.request("/v1/wallet/balance")
    def test_metered_byok_or_ambiguous(self):
        for data in [{"price":{"type":"PER_RESULT","currency":"USD","amount":.1}}, {"byok":True,"price":{"type":"PER_CALL","currency":"USD","amount":.1}}, {"price":{"type":"PER_CALL","currency":"USD","amount":0}}, {"price":{"type":"PER_CALL","currency":"USD","amount":.1,"tiers":[1]}}]:
            self.assertFalse(m.classify_inspect(data)["fixed_price_candidate"])
    def test_fixed_is_still_not_authorized(self):
        result = m.classify_inspect({"price":{"type":"PER_CALL","currency":"USD","amount":.1}})
        self.assertTrue(result["fixed_price_candidate"])
        self.assertFalse(result["execution_authorized"])

if __name__ == "__main__":
    unittest.main()
