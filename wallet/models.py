from django.db import models
from django.db.models import Q


class Account(models.Model):
    balance_paise = models.PositiveBigIntegerField(default=0)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(balance_paise__gte=0),
                name="balance_non_negative",
            ),
        ]

    def __str__(self):
        return f"Account {self.pk}"
