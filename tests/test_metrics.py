from __future__ import annotations

import unittest

from metrics import calculate_mtta, derive_sla_status, parse_alert_time, rebuild_metrics


class MetricsTests(unittest.TestCase):
    def test_raw_alert_time_conversion(self) -> None:
        self.assertEqual(parse_alert_time("May 4, 2026 @ 16:49:43.465"), "04 May 2026 16:49")

    def test_legacy_alert_detected_mapping(self) -> None:
        rebuilt = rebuild_metrics(
            {
                "alert_time": "04 May 2026 16:49",
                "email_sent_time": "04 May 2026 17:00",
                "severity": "Medium",
            }
        )
        self.assertEqual(rebuilt["alert_detected"], "04 May 2026 16:49")
        self.assertEqual(rebuilt["acknowledge_time"], "04 May 2026 17:00")

    def test_mtta_and_sla_breach(self) -> None:
        mtta = calculate_mtta("04 May 2026 16:49", "04 May 2026 18:00")
        self.assertEqual(mtta, 1.18)
        self.assertEqual(derive_sla_status("High", mtta), "Breached")

    def test_sla_within_threshold(self) -> None:
        self.assertEqual(derive_sla_status("Critical", 0.25), "Within SLA")


if __name__ == "__main__":
    unittest.main()
