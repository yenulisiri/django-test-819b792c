from django.db import models
from django.contrib.auth.models import User


class Calculation(models.Model):
    """
    Model to store calculation data.
    """
    num1 = models.FloatField(help_text="First number")
    num2 = models.FloatField(help_text="Second number")
    operation = models.CharField(
        max_length=1,
        choices=[
            ('+', 'Addition'),
            ('-', 'Subtraction'),
            ('*', 'Multiplication'),
            ('/', 'Division')
        ],
        help_text="Operation performed (+, -, *, /)"
    )
    result = models.FloatField(help_text="Result of the calculation")
    timestamp = models.DateTimeField(auto_now_add=True, help_text="Timestamp of the calculation")

    def __str__(self):
        return f"{self.num1} {self.operation} {self.num2} = {self.result}"