from django.conf import settings
from django.db import models

from reimbursements.common.base import SoftDeleteBaseModel


class Request(SoftDeleteBaseModel):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="requests",
    )

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)
    start_date = models.DateField()
    end_date = models.DateField()

    status = models.CharField(max_length=20, default="draft")

    class Meta:
        db_table = "requests"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return f"{self.title} ({self.status})"


class Expense(SoftDeleteBaseModel):

    request = models.ForeignKey(
        Request,
        on_delete=models.CASCADE,
        related_name="expenses",
    )

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)

    expense_datetime = models.DateTimeField()
    category = models.CharField(max_length=20)

    amount = models.DecimalField(max_digits=10, decimal_places=2)
    doc_url = models.URLField(blank=True, null=True)

    class Meta:
        db_table = "expenses"
        ordering = ["-expense_datetime"]
        indexes = [
            models.Index(fields=["category"]),
            models.Index(fields=["expense_datetime"]),
        ]

    def __str__(self):
        return f"{self.title} ({self.amount})"
