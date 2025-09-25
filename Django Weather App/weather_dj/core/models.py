from django.db import models

class WeatherSample(models.Model):
    city = models.CharField(max_length=120, db_index=True)
    temp = models.FloatField()
    humidity = models.IntegerField()
    description = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]
