from datetime import date
from django.db import models


class Documents(models.Model):
    name = models.CharField(max_length=50)
    type = models.CharField(max_length=10)
    size = models.CharField(max_length=10)
    uploadedBy = models.CharField(max_length=50)
    uploadedAt = models.DateField(default=date.today)
    category = models.CharField(max_length=50)
    is_secret = models.BooleanField(default=False)
    file = models.FileField(upload_to='documents/')


from django.db import models

class VisitLog(models.Model):
    ip_address = models.GenericIPAddressField(verbose_name="IP адрес")
    user_agent = models.TextField(verbose_name="User Agent")
    path = models.CharField(max_length=500, verbose_name="Путь")
    method = models.CharField(max_length=10, verbose_name="Метод")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="Время")
    session_key = models.CharField(max_length=40, blank=True, null=True)
    referer = models.URLField(blank=True, null=True)
    is_authenticated = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Лог посещения"
        verbose_name_plural = "Логи посещений"
    
    def __str__(self):
        return f"{self.timestamp} - {self.ip_address} - {self.path}"