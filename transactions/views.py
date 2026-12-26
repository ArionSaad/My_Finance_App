from datetime import date
from decimal import Decimal, InvalidOperation

from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from .models import (DEFAULT_COLUMNS, SECTION_CHOICES, Cell, Column, Month)


def ensure_setup():
    """Create default columns on first run, and any months that are missing."""
    if not Column.objects.exists():
        n = 0
        for section, names in DEFAULT_COLUMNS.items():
            for name in names:
                Column.objects.create(section=section, name=name, order=n)
                n += 1

    today = date.today()
    first = Month.objects.order_by("year", "month").first()
    y, m = (first.year, first.month) if first else (today.year, 1)

    have = set(Month.objects.values_list("year", "month"))
    new = []
    while (y, m) <= (today.year, today.month):
        if (y, m) not in have:
            new.append(Month(year=y, month=m))
        m += 1
        if m > 12:
            y, m = y + 1, 1
    Month.objects.bulk_create(new)


def month_table(request):
    ensure_setup()

    columns = Column.objects.filter(active=True)
    sections = [
        {"key": key, "name": name, "columns": [c for c in columns if c.section == key]}
        for key, name in SECTION_CHOICES
    ]

    cells = {(c.month_id, c.column_id): c for c in Cell.objects.all()}

    rows = []
    for month in Month.objects.all():  # newest first
        groups = []
        for s in sections:
            items, total = [], Decimal("0.00")
            for col in s["columns"]:
                cell = cells.get((month.id, col.id))
                amount = cell.amount if cell else None
                if amount is not None:
                    total += amount
                items.append({
                    "column": col,
                    "amount": amount,
                    "raw": str(amount) if amount is not None else "",
                    "note": cell.note if cell else "",
                })
            groups.append({"items": items, "total": total})
        rows.append({"month": month, "groups": groups})

    return render(request, "transactions/table.html", {"sections": sections, "rows": rows})


@require_POST
def save_cell(request):
    month = get_object_or_404(Month, pk=request.POST.get("month"))
    column = get_object_or_404(Column, pk=request.POST.get("column"))
    note = request.POST.get("note", "").strip()

    raw = request.POST.get("amount", "").replace("£", "").replace(",", "").strip()
    amount = None
    if raw:
        try:
            amount = Decimal(raw)
            if not amount.is_finite():
                raise InvalidOperation
            amount = amount.quantize(Decimal("0.01"))
        except InvalidOperation:
            return JsonResponse({"error": "Amount must be a number, e.g. 1234.50"}, status=400)

    if amount is None and not note:
        Cell.objects.filter(month=month, column=column).delete()
    else:
        Cell.objects.update_or_create(
            month=month, column=column, defaults={"amount": amount, "note": note}
        )
    return JsonResponse({"ok": True})