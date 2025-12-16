from django.contrib import admin

from django.contrib import admin
from .models import User, Image, ProcessedImage, RecognitionResult, RecognizedText, Report

admin.site.register(User)
admin.site.register(Image)
admin.site.register(ProcessedImage)
admin.site.register(RecognitionResult)
admin.site.register(RecognizedText)
admin.site.register(Report)