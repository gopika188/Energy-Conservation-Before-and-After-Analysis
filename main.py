def compute_appliance_savings(record, unit_tariff):
    """Calculate units saved, savings percentage, and cost savings for an appliance."""
    before_kwh = max(0.0, float(record["before_kwh"]))
    after_kwh = max(0.0, float(record["after_kwh"]))

    saved_kwh = round(before_kwh - after_kwh, 2)
    if before_kwh > 0:
        savings_pct = round((saved_kwh / before_kwh) * 100.0, 2)
    else:
        savings_pct = 0.0

    cost_saved = round(saved_kwh * unit_tariff, 2)

    if saved_kwh > 0:
        outcome = "Saved"
    elif saved_kwh < 0:
        outcome = "Increased"
    else:
        outcome = "No Change"

    return {
        "appliance_id": record["appliance_id"],
        "name": record["name"],
        "intervention": record.get("intervention", "Standard Upgrade"),
        "before_kwh": round(before_kwh, 2),
        "after_kwh": round(after_kwh, 2),
        "saved_kwh": saved_kwh,
        "savings_pct": savings_pct,
        "cost_saved": cost_saved,
        "outcome": outcome,
    }


def rank_appliances(records, rank_by="saved_kwh"):
    """
    Rank appliances in descending order of achieved savings.
    rank_by options: 'saved_kwh', 'savings_pct', or 'cost_saved'.
    """
    ranked = list(records)
    n = len(ranked)

    for i in range(n):
        for j in range(i + 1, n):
            a = ranked[j]
            b = ranked[i]
            swap = False

            if a[rank_by] != b[rank_by]:
                swap = a[rank_by] > b[rank_by]
            elif a["saved_kwh"] != b["saved_kwh"]:
                swap = a["saved_kwh"] > b["saved_kwh"]
            elif a["savings_pct"] != b["savings_pct"]:
                swap = a["savings_pct"] > b["savings_pct"]

            if swap:
                ranked[i], ranked[j] = ranked[j], ranked[i]

    for idx, item in enumerate(ranked):
        item["rank"] = idx + 1

    return ranked


def print_conservation_report(ranked_items, unit_tariff, period_label):
    """Display appliance-wise before/after comparison, savings %, and rankings."""
    total_before = round(sum(r["before_kwh"] for r in ranked_items), 2)
    total_after = round(sum(r["after_kwh"] for r in ranked_items), 2)
    total_saved = round(total_before - total_after, 2)
    overall_pct = round((total_saved / total_before) * 100.0, 2) if total_before > 0 else 0.0
    total_cost_saved = round(total_saved * unit_tariff, 2)

    print("=" * 108)
    print(f"ENERGY CONSERVATION BEFORE-AND-AFTER REPORT ({period_label.upper()}) | Tariff: ₹{unit_tariff:.2f}/kWh")
    print("=" * 108)
    print(
        f"{'Rank':>4} {'ID':<5} {'Appliance':<18} {'Before(kWh)':>11} {'After(kWh)':>10} "
        f"{'Saved(kWh)':>10} {'Saved(%)':>9} {'CostSaved(₹)':>12} {'Status'}"
    )
    print("-" * 108)

    for r in ranked_items:
        print(
            f"{r['rank']:>4} {r['appliance_id']:<5} {r['name']:<18} {r['before_kwh']:>11.2f} "
            f"{r['after_kwh']:>10.2f} {r['saved_kwh']:>+10.2f} {r['savings_pct']:>8.2f}% "
            f"{r['cost_saved']:>+12.2f} {r['outcome']}"
        )

    print("-" * 108)
    print(f"Total Before Usage  : {total_before:.2f} kWh")
    print(f"Total After Usage   : {total_after:.2f} kWh")
    print(f"Total Energy Saved  : {total_saved:+.2f} kWh ({overall_pct:+.2f}%)")
    print(f"Estimated Cost Saved: ₹{total_cost_saved:+.2f}")

    if ranked_items:
        top = ranked_items[0]
        print(
            f"Top Performer       : {top['name']} ({top['appliance_id']}) "
            f"with {top['saved_kwh']:+.2f} kWh ({top['savings_pct']:+.2f}%) saved."
        )
    print("=" * 108 + "\n")


def main():
    unit_tariff = 6.50  # Average electricity rate in INR per kWh
    period_label = "Monthly Comparison (Pre vs. Post Intervention)"

    appliances_data = [
        {
            "appliance_id": "A01",
            "name": "Split AC (1.5 Ton)",
            "intervention": "Inverter upgrade + 24C thermostat",
            "before_kwh": 240.0,
            "after_kwh": 156.0,
        },
        {
            "appliance_id": "A02",
            "name": "Storage Water Heater",
            "intervention": "Timer scheduling + insulation wrap",
            "before_kwh": 95.0,
            "after_kwh": 62.0,
        },
        {
            "appliance_id": "A03",
            "name": "Lighting & Fans",
            "intervention": "LED bulbs + BLDC ceiling fans",
            "before_kwh": 88.0,
            "after_kwh": 51.0,
        },
        {
            "appliance_id": "A04",
            "name": "Refrigerator",
            "intervention": "Door gasket seal + coil cleaning",
            "before_kwh": 54.0,
            "after_kwh": 46.0,
        },
        {
            "appliance_id": "A05",
            "name": "Washing Machine",
            "intervention": "Cold-water wash + full-load cycles",
            "before_kwh": 22.0,
            "after_kwh": 24.0,
        },
    ]

    evaluated = [compute_appliance_savings(item, unit_tariff) for item in appliances_data]
    ranked = rank_appliances(evaluated, rank_by="saved_kwh")
    print_conservation_report(ranked, unit_tariff, period_label)


if __name__ == "__main__":
    main()
