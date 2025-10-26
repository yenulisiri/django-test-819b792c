from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer


class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.valid_data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': '+'
        }
        self.invalid_data = {
            'num1': 10.0,
            'num2': 0.0,
            'operation': '/'
        }
        self.missing_data = {
            'num1': 10.0,
            'operation': '+'
        }

    def test_serializer_valid_data(self):
        """Test serializer with valid data."""
        serializer = CalculationSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.num1, 10.0)
        self.assertEqual(calculation.num2, 5.0)
        self.assertEqual(calculation.operation, '+')
        self.assertEqual(calculation.result, 15.0)

    def test_serializer_invalid_data(self):
        """Test serializer with invalid data (division by zero)."""
        serializer = CalculationSerializer(data=self.invalid_data)
        self.assertFalse(serializer.is_valid())
        with self.assertRaises(ValidationError) as context:
            serializer.validate(serializer.initial_data)
        self.assertEqual(context.exception.detail[0], "Division by zero is not allowed.")

    def test_serializer_missing_data(self):
        serializer = CalculationSerializer(data=self.missing_data)
        self.assertFalse(serializer.is_valid())
        with self.assertRaises(ValidationError) as context:
            serializer.validate(serializer.initial_data)
        self.assertEqual(context.exception.detail[0], "All fields (num1, num2, operation) are required.")