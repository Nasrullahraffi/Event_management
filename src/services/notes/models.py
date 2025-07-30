from django.db import models


class Note(models.Model):
    title = models.CharField(max_length=255, null=True, blank=True, help_text="Note title")
    content = models.TextField(null=True, blank=False, help_text="Note content")

    user = models.ForeignKey(
        'accounts.User',
        related_name='notes',
        on_delete=models.CASCADE
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'Note'
        verbose_name_plural = 'Notes'
        ordering = ['-created_at']
