from django.contrib import admin
from .models import DatasetHistory


@admin.register(DatasetHistory)
class DatasetHistoryAdmin(admin.ModelAdmin):
    list_display = ['filename', 'upload_time', 'total_count', 'avg_flowrate', 'avg_pressure', 'avg_temperature']
    list_filter = ['upload_time']
    search_fields = ['filename']
    readonly_fields = ['upload_time']
    ordering = ['-upload_time']
