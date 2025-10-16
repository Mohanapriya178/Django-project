# app1/models.py
from django.db import models
from django.contrib.auth.models import User

# Meditation model
class Meditation(models.Model):
    title = models.CharField(max_length=150)
    category = models.CharField(max_length=50)
    spotify_id = models.CharField(max_length=100, null=True, blank=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.title

# Yoga Pose model
class YogaPose(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    duration_seconds = models.IntegerField(default=60)
    image_url = models.URLField(blank=True, null=True)

    def __str__(self):
        return self.name

# Breathing Exercise model (new)
class BreathingExercise(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    duration_seconds = models.IntegerField(default=60)

    def __str__(self):
        return self.name

# Yoga progress for each user
class YogaProgress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField()
    duration_minutes = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.user.username} - {self.date} - {self.duration_minutes} min"

# User preferred free time for reminders
class UserFreeTime(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    preferred_time = models.TimeField()

    def __str__(self):
        return f"{self.user.username} - {self.preferred_time}"

# User analysis (quiz results + recommendation) (new)


class UserAnalysis(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    stress = models.CharField(max_length=20)  # e.g., 'low', 'medium', 'high'
    anxiety = models.CharField(max_length=20)  # e.g., 'no', 'sometimes', 'often'
    focus = models.CharField(max_length=20)  # e.g., 'good', 'average', 'poor'
    sleep = models.CharField(max_length=20)  # e.g., 'good', 'average', 'poor'
    recommended_category = models.CharField(max_length=50)  # e.g., 'Breathing'
    details = models.TextField(blank=True, null=True)  # NEW: Add this field
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.created_at}"


class DiaryEntry(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='diary_entries')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']  # latest first

    def __str__(self):
        return f"{self.user.username} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
