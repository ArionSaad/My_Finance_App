from collections import defaultdict
from decimal import Decimal

from django.db.models import Sum
from django.shortcuts import render

from .models import KIND_CHOICES, Line, Month

ZERO = Decimal("0.00")


def month_table(request):
    # One query: total per month per kind
    totals = defaultdict(dict)
    for r in Line.objects.values("month_id", "kind").annotate(t=Sum("amount")):
        totals[r["month_id"]][r["kind"]] = r["t"]

    rows = []
    for m in Month.objects.all():  # newest first, per the model's ordering
        groups = []
        for _, kinds in KIND_CHOICES:
            values = [totals[m.id].get(kind, ZERO) for kind, _ in kinds]
            groups.append({"values": values, "total": sum(values, ZERO)})
        rows.append({"month": m, "groups": groups})

    headers = [
        {"name": name, "labels": [label for _, label in kinds]}
        for name, kinds in KIND_CHOICES
    ]
    return render(request, "transactions/table.html", {"headers": headers, "rows": rows})