import calendar
from decimal import Decimal

from django.db import models
from django.db.models import Sum


class Month(models.Model):
    year = models.PositiveSmallIntegerField()
    month = models.PositiveSmallIntegerField(
        choices=[(i, calendar.month_name[i]) for i in range(1, 13)]
    )
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-year", "-month"]
        constraints = [
            models.UniqueConstraint(fields=["year", "month"], name="one_row_per_month")
        ]

    def __str__(self):
        return f"{calendar.month_name[self.month]} {self.year}"

    def total(self, section):
        result = self.lines.filter(kind__in=SECTIONS[section]).aggregate(t=Sum("amount"))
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


# Which kinds belong to which section
SECTIONS = {
    "earnings": ["salary", "interest", "other_earning"],
    "spendings": ["credit_card", "energy", "water", "internet", "phone",
                 "council_tax", "other_spending"],
    "savings":  ["easy_access", "regular", "isa"],
}

KIND_CHOICES = [
    ("Earnings", [
        ("salary", "Salary"),
        ("interest", "Interest"),
        ("other_earning", "Other earnings"),
    ]),
    ("Spending", [
        ("credit_card", "Credit card"),
        ("energy", "Energy"),
        ("water", "Water"),
        ("internet", "Internet"),
        ("phone", "Phone"),
        ("council_tax", "Council tax"),
        ("other_spending", "Other spending"),
    ]),
    ("Savings", [
        ("easy_access", "Easy access"),
        ("regular", "Regular saver"),
        ("isa", "ISA"),
    ]),
]


class Line(models.Model):
    month = models.ForeignKey(Month, on_delete=models.CASCADE, related_name="lines")
    kind = models.CharField(max_length=20, choices=KIND_CHOICES)
    label = models.CharField(
        max_length=100, blank=True,
        help_text="e.g. the card name, or the provider. Optional.",
    )
    amount = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        ordering = ["month", "kind", "label"]

    @property
    def section(self):
        for name, kinds in SECTIONS.items():
            if self.kind in kinds:
                return name

    def __str__(self):
        return f"{self.month}: {self.get_kind_display()} {self.label} {self.amount}"