from django.db import models

# Create your models here.


class Task(models.Model):
    title = models.CharField(max_length=255)
    due_date = models.DateField(null=True, blank=True)
    estimated_hours = models.FloatField()
    importance = models.IntegerField(default=5)  # 1-10 scale
    # We will store dependencies as a simple JSON list for this assignment
    dependencies = models.JSONField(default=list, blank=True)

    def __str__(self):
        return self.title