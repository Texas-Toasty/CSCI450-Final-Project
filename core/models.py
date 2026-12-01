import uuid
from django.db import models
from django.conf import settings

# Create your models here.
class Poll(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="polls",
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class TimeSlot(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name="time_slots")
    start_time = models.DateTimeField()
    end_time = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["start_time"]

    def __str__(self):
        return f"{self.poll.title}: {self.start_time:%Y-%m-%d %H:%M}"

class Respondent(models.Model):
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE, related_name="respondents")
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["poll", "name"], name="unique_name_per_poll"),
        ]

    def __str__(self):
        return f"{self.name} ({self.poll.title})"

class Availability(models.Model):
    class Choice(models.TextChoices):
        YES = "yes", "Yes"
        MAYBE = "maybe", "If needed"
        NO = "no", "No"

    respondent = models.ForeignKey(Respondent, on_delete=models.CASCADE, related_name="availabilities")
    time_slot = models.ForeignKey(TimeSlot, on_delete=models.CASCADE, related_name="availabilities")
    choice = models.CharField(max_length=10, choices=Choice.choices, default=Choice.NO)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["respondent", "time_slot"], name="one_answer_per_slot"),
        ]
        verbose_name_plural = "availabilities"