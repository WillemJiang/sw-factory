"""Supplementary coverage for REQ-01 v1 priority filtering (new file; no existing test touched)."""
import unittest

from app.tickets import list_tickets


class PriorityFilterTests(unittest.TestCase):
    def test_filter_excludes_non_matching_rows(self):
        status, r = list_tickets({"priority": "high"}, "acme")
        self.assertEqual(status, 200)
        ids = [x["id"] for x in r["items"]]
        self.assertEqual(ids, ["T-104", "T-102"])
        self.assertNotIn("T-101", ids)
        self.assertNotIn("T-103", ids)

    def test_invalid_priority_rejected_for_any_tenant(self):
        for tenant in ("acme", "other", "missing"):
            with self.subTest(tenant=tenant):
                status, r = list_tickets({"priority": "urgent"}, tenant)
                self.assertEqual((status, r["error"]["code"]), (400, "INVALID_PRIORITY"))

    def test_total_is_count_before_pagination(self):
        _, r = list_tickets({"priority": "high", "page_size": "1", "page": "3"}, "acme")
        self.assertEqual(r["items"], [])
        self.assertEqual(r["total"], 2)
        self.assertEqual((r["page"], r["page_size"]), (3, 1))

    def test_priority_without_matching_rows(self):
        status, r = list_tickets({"priority": "medium"}, "other")
        self.assertEqual(status, 200)
        self.assertEqual(r["items"], [])
        self.assertEqual(r["total"], 0)

    def test_response_shape_unchanged(self):
        _, r = list_tickets({"priority": "low"}, "acme")
        self.assertEqual(sorted(r.keys()), ["items", "page", "page_size", "total"])
