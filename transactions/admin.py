from django.contrib import admin
from .models import Cell, Column, Month


@admin.register(Column)
class ColumnAdmin(admin.ModelAdmin):
    list_display = ["name", "section", "order", "active"]
    list_editable = ["order", "active"]
    list_filter = ["section"]


@admin.register(Month)
class MonthAdmin(admin.ModelAdmin):
    list_display = ["__str__"]


@admin.register(Cell)
class CellAdmin(admin.ModelAdmin):
    list_display = ["month", "column", "amount", "note"]
    list_filter = ["month__year", "column"]