"""
Tests for reports API endpoints (quarterly performance and monthly trends).
"""
import pytest


class TestQuarterlyReportsEndpoints:
    """Test suite for /api/reports/quarterly."""

    def test_get_all_quarterly_reports(self, client):
        """Test getting quarterly reports without filters."""
        response = client.get("/api/reports/quarterly")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

        first = data[0]
        for field in ["quarter", "total_orders", "total_revenue", "delivered_orders",
                      "avg_order_value", "fulfillment_rate"]:
            assert field in first

    def test_quarterly_reports_sorted(self, client):
        """Test that quarters come back in chronological order."""
        data = client.get("/api/reports/quarterly").json()
        quarters = [q["quarter"] for q in data]
        assert quarters == sorted(quarters)

    def test_quarterly_reports_match_orders(self, client):
        """Test that quarterly totals add up to the orders endpoint."""
        orders = client.get("/api/orders").json()
        data = client.get("/api/reports/quarterly").json()

        assert sum(q["total_orders"] for q in data) == len(orders)
        expected_revenue = sum(o["total_value"] for o in orders)
        assert abs(sum(q["total_revenue"] for q in data) - expected_revenue) < 0.1

    def test_quarterly_reports_calculations(self, client):
        """Test average order value and fulfillment rate calculations."""
        data = client.get("/api/reports/quarterly").json()

        for q in data:
            assert q["total_orders"] > 0
            assert abs(q["avg_order_value"] - q["total_revenue"] / q["total_orders"]) < 0.01
            expected_rate = q["delivered_orders"] / q["total_orders"] * 100
            assert abs(q["fulfillment_rate"] - expected_rate) < 0.1
            assert 0 <= q["fulfillment_rate"] <= 100

    def test_get_quarterly_reports_by_warehouse(self, client):
        """Test that the warehouse filter narrows quarterly results."""
        orders = client.get("/api/orders?warehouse=Tokyo").json()
        data = client.get("/api/reports/quarterly?warehouse=Tokyo").json()

        assert sum(q["total_orders"] for q in data) == len(orders)

    def test_get_quarterly_reports_by_status(self, client):
        """Test that a Delivered-only filter gives a 100% fulfillment rate."""
        data = client.get("/api/reports/quarterly?status=Delivered").json()
        assert len(data) > 0
        for q in data:
            assert q["fulfillment_rate"] == 100.0

    def test_get_quarterly_reports_by_quarter(self, client):
        """Test that a quarter filter returns only that quarter."""
        data = client.get("/api/reports/quarterly?month=Q2-2025").json()
        assert [q["quarter"] for q in data] == ["Q2-2025"]

    def test_get_quarterly_reports_multiple_filters(self, client):
        """Test combined filters against the orders endpoint."""
        query = "warehouse=London&category=Sensors&month=Q1-2025"
        orders = client.get(f"/api/orders?{query}").json()
        data = client.get(f"/api/reports/quarterly?{query}").json()

        assert sum(q["total_orders"] for q in data) == len(orders)

    def test_quarterly_reports_all_filter_values(self, client):
        """Test that 'all' filter values behave like no filters."""
        unfiltered = client.get("/api/reports/quarterly").json()
        all_values = client.get(
            "/api/reports/quarterly?warehouse=all&category=all&status=all&month=all"
        ).json()
        assert unfiltered == all_values

    def test_quarterly_reports_empty_result(self, client):
        """Test that a filter with no matches returns an empty list."""
        response = client.get("/api/reports/quarterly?warehouse=Nonexistent")
        assert response.status_code == 200
        assert response.json() == []


class TestMonthlyTrendsEndpoints:
    """Test suite for /api/reports/monthly-trends."""

    def test_get_all_monthly_trends(self, client):
        """Test getting monthly trends without filters."""
        response = client.get("/api/reports/monthly-trends")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0

        for month in data:
            assert isinstance(month["month"], str)
            assert len(month["month"]) == 7  # YYYY-MM
            assert isinstance(month["order_count"], int)
            assert isinstance(month["revenue"], (int, float))
            assert isinstance(month["delivered_count"], int)
            assert month["delivered_count"] <= month["order_count"]

    def test_monthly_trends_sorted(self, client):
        """Test that months come back in chronological order."""
        data = client.get("/api/reports/monthly-trends").json()
        months = [m["month"] for m in data]
        assert months == sorted(months)

    def test_monthly_trends_match_quarterly(self, client):
        """Test that monthly totals agree with quarterly totals."""
        monthly = client.get("/api/reports/monthly-trends").json()
        quarterly = client.get("/api/reports/quarterly").json()

        assert sum(m["order_count"] for m in monthly) == sum(q["total_orders"] for q in quarterly)
        assert abs(sum(m["revenue"] for m in monthly)
                   - sum(q["total_revenue"] for q in quarterly)) < 0.1

    def test_get_monthly_trends_by_month(self, client):
        """Test that a single-month filter returns only that month."""
        data = client.get("/api/reports/monthly-trends?month=2025-03").json()
        assert [m["month"] for m in data] == ["2025-03"]

    def test_get_monthly_trends_by_quarter(self, client):
        """Test that a quarter filter returns its three months."""
        data = client.get("/api/reports/monthly-trends?month=Q3-2025").json()
        assert [m["month"] for m in data] == ["2025-07", "2025-08", "2025-09"]

    def test_get_monthly_trends_by_category(self, client):
        """Test that the category filter matches the orders endpoint."""
        orders = client.get("/api/orders?category=Sensors").json()
        data = client.get("/api/reports/monthly-trends?category=Sensors").json()

        assert sum(m["order_count"] for m in data) == len(orders)

    def test_monthly_trends_empty_result(self, client):
        """Test that a filter with no matches returns an empty list."""
        response = client.get("/api/reports/monthly-trends?category=Nonexistent")
        assert response.status_code == 200
        assert response.json() == []
