from django.db import models
from django.utils import timezone
from accounts.models import User


class Ticket(models.Model):
    STATUS_CHOICES = (
        ('new', 'Новое'),
        ('in_progress', 'В работе'),
        ('pending', 'Ожидание'),
        ('resolved', 'Решено'),
        ('closed', 'Закрыто'),
        ('rejected', 'Отклонено'),
    )
    
    PRIORITY_CHOICES = (
        ('low', 'Низкий'),
        ('medium', 'Средний'),
        ('high', 'Высокий'),
        ('urgent', 'Срочный'),
    )
    client_name = models.CharField('ФИО клиента', max_length=200)
    client_phone = models.CharField('Телефон клиента', max_length=20)
    client_account = models.CharField('Лицевой счет', max_length=50, blank=True, null=True)
    client_email = models.EmailField('Email клиента', blank=True, null=True)
    title = models.CharField('Тема обращения', max_length=200)
    description = models.TextField('Описание проблемы')
    status = models.CharField('Статус',max_length=20,choices=STATUS_CHOICES,default='new'
    )
    priority = models.CharField('Приоритет',max_length=20,choices=PRIORITY_CHOICES,default='medium')
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_tickets',
        verbose_name='Создатель обращения'
    )
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tickets',
        verbose_name='Ответственный специалист',
        limit_choices_to={'role': 'back_office'} 
    )
    
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    resolved_at = models.DateTimeField('Дата решения', null=True, blank=True)
    deadline = models.DateTimeField('Срок решения', null=True, blank=True)
    
    class Meta:
        verbose_name = 'Обращение'
        verbose_name_plural = 'Обращения'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', 'priority']),
            models.Index(fields=['client_phone']),
            models.Index(fields=['client_account']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"#{self.id} - {self.client_name} - {self.title}"
    
    def save(self, *args, **kwargs):
        if self.status == 'resolved' and not self.resolved_at:
            self.resolved_at = timezone.now()
        elif self.status != 'resolved':
            self.resolved_at = None
        
        super().save(*args, **kwargs)
    

    
class Comment(models.Model):
    ticket = models.ForeignKey(Ticket,on_delete=models.CASCADE,related_name='comments',verbose_name='Обращение')
    author = models.ForeignKey(User,on_delete=models.CASCADE,related_name='comments',verbose_name='Автор')
    text = models.TextField('Текст комментария')
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обновления', auto_now=True)
    
    class Meta:
        verbose_name = 'Комментарий'
        verbose_name_plural = 'Комментарии'
        ordering = ['created_at']
    
    def __str__(self):
        return f"Комментарий #{self.id} к обращению #{self.ticket.id}"
    
    def save(self, *args, **kwargs):
        if not self.pk:
            self.ticket.updated_at = timezone.now()
            self.ticket.save(update_fields=['updated_at'])
        super().save(*args, **kwargs)