import calendar
from decimal import Decimal

from django.db import models
from django.db.models import Sum


class Month(models.Model):
    year = models.PositiveSmallIntegerField()
    month = models.PositiveSmallIntegerField(
        choices=[(i, calendar.month_name[i]) for i in range(1, 13)]
    )

    class Meta:
        ordering = ["-year", "-month"]
        constraints = [
            models.UniqueConstraint(fields=["year", "month"], name="one_row_per_month")
        ]

    def __str__(self):
        return f"{calendar.month_name[self.month]} {self.year}"

    def total(self, section):
        result = self.lines.filter(kind__in=DEFAULT_COLUMNS[section]).aggregate(t=Sum("amount"))
        return result["t"] or Decimal("0.00")

    @property
    def total_earnings(self):
        return self.total("earnings")

    @property
    def total_spending(self):
        return self.total("spendings")

    @property
    def total_savings(self):
        return self.total("savings")


SECTION_CHOICES = [
    ("earnings", "Earnings"),
    ("spending", "Spending"),
    ("savings", "Savings"),
]

DEFAULT_COLUMNS = {
    "earnings": ["Salary", "Interest", "Other"],
    "spending": ["Credit card", "Energy", "Water", "Internet", "Phone",
                 "Council tax", "Other"],
    "savings": ["Easy access", "Regular saver", "ISA"],
}


class Column(models.Model):
    section = models.CharField(max_length=10, choices=SECTION_CHOICES)
    name = models.CharField(max_length=100)
    order = models.PositiveSmallIntegerField(default=0)
    active = models.BooleanField(
        default=True, help_text="Untick to hide the column without losing its data."
    )

    class Meta:
        ordering = ["order", "id"]
        constraints = [
            models.UniqueConstraint(fields=["section", "name"], name="unique_column_name")
        ]

    def __str__(self):
        return f"{self.get_section_display()}: {self.name}"

class Cell(models.Model):
    month = models.ForeignKey(Month, on_delete=models.CASCADE, related_name="cells")
    # PROTECT stops you deleting a column that still has data. Hide it instead.
    column = models.ForeignKey(Column, on_delete=models.PROTECT, related_name="cells")
    amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    note = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["month", "column"], name="one_cell_per_month_column")
        ]

    def __str__(self):
        return f"{self.month} / {self.column.name}: {self.amount}"

# class Line(models.Model):
#     month = models.ForeignKey(Month, on_delete=models.CASCADE, related_name="lines")
#     kind = models.CharField(max_length=20, choices=KIND_CHOICES)
#     label = models.CharField(
#         max_length=100, blank=True,
#         help_text="e.g. the card name, or the provider. Optional.",
#     )
#     amount = models.DecimalField(max_digits=12, decimal_places=2)

#     class Meta:
#         ordering = ["month", "kind", "label"]

#     @property
#     def section(self):
#         for name, kinds in SECTIONS.items():
#             if self.kind in kinds:
#                 return name

#     def __str__(self):
#         return f"{self.month}: {self.get_kind_display()} {self.label} {self.amount}"