# app1/admin.py
from django.contrib import admin
from app1 import models

admin.site.register(models.UserFreeTime)
admin.site.register(models.Meditation)
admin.site.register(models.YogaPose)
admin.site.register(models.YogaProgress)
admin.site.register(models.BreathingExercise)  # new
admin.site.register(models.UserAnalysis)      # new
