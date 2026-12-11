#!/usr/bin/env python3
"""
MSME AI Cash Flow Estimator
Starter script for Indian MSME working capital and cash runway forecasting.
Uses sample invoice ageing data and simple heuristics (extend with real AI later).
"""

from datetime import datetime, timedelta
from typing import List, Dict

# Sample data representing a typical Indian MSME (trading/manufacturing)
# Amounts in INR. Ages in days.
SAMPLE_RECEIVABLES = [
    {"invoice_id": "INV-001", "amount": 250000, "age_days": 15, "gst_status": "filed"},
    {"invoice_id": "INV-002", "amount": 180000, "age_days": 45, "gst_status": "filed"},
    {"invoice_id": "INV-003", "amount": 320000, "age_days": 75, "gst_status": "pending"},  # Overdue
    {"invoice_id": "INV-004", "amount": 95000, "age_days": 10, "gst_status": "filed"},
]

SAMPLE_PAYABLES = [
    {"bill_id": "BILL-101", "amount": 120000, "due_days": 20},
    {"bill_id": "BILL-102", "amount": 85000, "due_days": 40},
]

# Approximate inventory and other parameters
INVENTORY_VALUE = 450000  # INR
MONTHLY_SALES = 800000
MONTHLY_PURCHASES = 550000
CURRENT_CASH = 180000


def calculate_ccc(receivables: List[Dict], payables: List[Dict], inventory: float, monthly_sales: float, monthly_purchases: float) -> Dict:
    """
    Calculate Cash Conversion Cycle (CCC) = DIO + DSO - DPO
    Simplified version using averages.
    """
    total_receivables = sum(r["amount"] for r in receivables)
    avg_dso = sum(r["age_days"] * r["amount"] for r in receivables) / total_receivables if total_receivables else 0

    total_payables = sum(p["amount"] for p in payables)
    avg_dpo = sum(p["due_days"] * p["amount"] for p in payables) / total_payables if total_payables else 0

    # Days Inventory Outstanding (simplified: inventory / daily COGS)
    daily_cogs = monthly_purchases / 30
    dio = inventory / daily_cogs if daily_cogs else 0

    ccc = dio + avg_dso - avg_dpo

    return {
        "DIO": round(dio, 1),
        "DSO": round(avg_dso, 1),
        "DPO": round(avg_dpo, 1),
        "CCC_days": round(ccc, 1),
        "total_receivables": total_receivables,
        "overdue_receivables": sum(r["amount"] for r in receivables if r["age_days"] > 45),
    }


def estimate_working_capital(ccc_days: float, monthly_sales: float) -> float:
    """Rough working capital need based on CCC."""
    daily_sales = monthly_sales / 30
    return round(ccc_days * daily_sales, 0)


def forecast_cash_runway(current_cash: float, receivables: List[Dict], payables: List[Dict], monthly_burn: float = 200000) -> Dict:
    """
    Simple 90-day cash forecast.
    Assumes partial collection of receivables based on age and GST status.
    Placeholder for AI model that learns collection patterns.
    """
    projected_inflows = 0
    for r in receivables:
        # Collection probability decreases with age; GST pending reduces probability
        prob = max(0.3, 1 - (r["age_days"] / 120))
        if r["gst_status"] == "pending":
            prob *= 0.7
        projected_inflows += r["amount"] * prob

    projected_outflows = sum(p["amount"] for p in payables) + monthly_burn * 3  # 90 days

    net_90_day = current_cash + projected_inflows - projected_outflows
    runway_days = (current_cash / (monthly_burn / 30)) if monthly_burn else 999

    alerts = []
    if net_90_day < 0:
        alerts.append("Potential cash shortfall in next 90 days. Prioritize collections on overdue invoices.")
    if any(r["age_days"] > 60 for r in receivables):
        alerts.append("High-age receivables detected. Consider TReDS or formal follow-up under MSMED Act.")
    if any(r["gst_status"] == "pending" for r in receivables):
        alerts.append("Pending GST on some invoices may delay collections. File returns promptly.")

    return {
        "projected_inflows_90d": round(projected_inflows, 0),
        "projected_outflows_90d": round(projected_outflows, 0),
        "net_position_90d": round(net_90_day, 0),
        "estimated_runway_days": round(runway_days, 1),
        "alerts": alerts,
    }


def main():
    print("=" * 60)
    print("MSME AI Cash Flow Estimator — Starter Demo")
    print("Date:", datetime.now().strftime("%Y-%m-%d"))
    print("=" * 60)

    metrics = calculate_ccc(SAMPLE_RECEIVABLES, SAMPLE_PAYABLES, INVENTORY_VALUE, MONTHLY_SALES, MONTHLY_PURCHASES)
    wc_need = estimate_working_capital(metrics["CCC_days"], MONTHLY_SALES)
    forecast = forecast_cash_runway(CURRENT_CASH, SAMPLE_RECEIVABLES, SAMPLE_PAYABLES)

    print(f"\nCash Conversion Cycle: {metrics['CCC_days']} days")
    print(f"  DIO: {metrics['DIO']} | DSO: {metrics['DSO']} | DPO: {metrics['DPO']}")
    print(f"Total Receivables: ₹{metrics['total_receivables']:,}")
    print(f"Overdue (>45 days): ₹{metrics['overdue_receivables']:,}")
    print(f"\nEstimated Working Capital Need: ₹{wc_need:,}")
    print(f"Current Cash: ₹{CURRENT_CASH:,}")
    print(f"\n90-Day Forecast:")
    print(f"  Projected Inflows: ₹{forecast['projected_inflows_90d']:,}")
    print(f"  Projected Outflows: ₹{forecast['projected_outflows_90d']:,}")
    print(f"  Net Position: ₹{forecast['net_position_90d']:,}")
    print(f"  Cash Runway (approx): {forecast['estimated_runway_days']} days")

    if forecast["alerts"]:
        print("\nAlerts & Recommendations:")
        for alert in forecast["alerts"]:
            print(f"  • {alert}")
    else:
        print("\nNo critical alerts. Cash position looks manageable.")

    print("\n" + "=" * 60)
    print("Next: Replace sample data with real GST/UPI/invoice exports.")
    print("Extend with ML model for collection probability or LLM insights.")


if __name__ == "__main__":
    main()
