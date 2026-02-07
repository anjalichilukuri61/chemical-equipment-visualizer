from django.db import models
from django.utils import timezone


class DatasetHistory(models.Model):
    filename = models.CharField(max_length=255)
    upload_time = models.DateTimeField(default=timezone.now)
    total_count = models.IntegerField()
    avg_flowrate = models.FloatField()
    avg_pressure = models.FloatField()
    avg_temperature = models.FloatField()
    type_distribution = models.JSONField()

    def __str__(self):
        return f"{self.filename} - {self.upload_time.strftime('%Y-%m-%d %H:%M')}"

    class Meta:
        ordering = ['-upload_time']
