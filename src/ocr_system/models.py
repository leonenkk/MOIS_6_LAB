from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Administrator'),
        ('operator', 'Operator'),
        ('analyst', 'Analyst'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='operator', verbose_name="Роль")

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class Image(models.Model):
    STATUS_CHOICES = (
        ('uploaded', 'Загружено'),
        ('processing', 'В обработке'),
        ('completed', 'Завершено'),
        ('error', 'Ошибка'),
    )

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='images', verbose_name="Владелец")
    filename = models.CharField(max_length=255, verbose_name="Имя файла")
    image_file = models.ImageField(upload_to='uploads/', verbose_name="Файл")
    uploadDate = models.DateTimeField(auto_now_add=True, verbose_name="Дата загрузки")
    format = models.CharField(max_length=10, blank=True, verbose_name="Формат")
    size = models.BigIntegerField(default=0, verbose_name="Размер (байт)")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='uploaded', verbose_name="Статус")

    metadata = models.JSONField(default=dict, blank=True, verbose_name="Метаданные")

    def save(self, *args, **kwargs):
        if self.image_file:
            self.size = self.image_file.size
            self.filename = self.image_file.name
            self.format = self.image_file.name.split('.')[-1].upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.filename} [{self.status}]"


class ProcessedImage(models.Model):
    originalImage = models.OneToOneField(Image, on_delete=models.CASCADE, related_name='processed_version')
    processed_file = models.ImageField(upload_to='processed/', verbose_name="Обработанный файл")
    processingSteps = models.JSONField(default=list, verbose_name="Шаги обработки")
    quality = models.FloatField(default=1.0, verbose_name="Оценка качества")


class RecognizedText(models.Model):
    content = models.TextField(verbose_name="Распознанный текст")
    confidence = models.FloatField(verbose_name="Уверенность (0-1)")
    recognitionDate = models.DateTimeField(auto_now_add=True)
    language = models.CharField(max_length=10, default='rus')

    def __str__(self):
        return self.content[:50] + "..."


class RecognitionResult(models.Model):
    image = models.OneToOneField(Image, on_delete=models.CASCADE, related_name='result')
    recognizedText = models.OneToOneField(RecognizedText, on_delete=models.CASCADE)
    processingTime = models.FloatField(help_text="Время в секундах", verbose_name="Время обработки")
    status = models.CharField(max_length=50, default='Success')

    def __str__(self):
        return f"Result for {self.image.id}"


class Report(models.Model):
    title = models.CharField(max_length=200, verbose_name="Название отчета")
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Автор (Аналитик)")
    createdDate = models.DateTimeField(auto_now_add=True)
    content = models.TextField(verbose_name="Содержание отчета")

    def __str__(self):
        return self.title
