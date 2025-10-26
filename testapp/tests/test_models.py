from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation


class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_model_creation(self):
        """Test creating model instances."""
        calculation = Calculation.objects.create(
            num1=10.0,
            num2=5.0,
            operation='+',
            result=15.0  # Calculated result, but needs a value for creation
        )
        self.assertEqual(calculation.num1, 10.0)
        self.assertEqual(calculation.num2, 5.0)
        self.assertEqual(calculation.operation, '+')
        self.assertEqual(calculation.result, 15.0)  # Verify saved result

    def test_model_validation(self):
        """Test model field validations."""
        with self.assertRaises(ValidationError):
            Calculation.objects.create(num1=1.0, num2=2.0, operation='x', result=3.0)

    def test_model_methods(self):
        """Test custom model methods."""
        calculation = Calculation.objects.create(
            num1=7.0,
            num2=3.0,
            operation='-',
            result=4.0
        )
        self.assertEqual(str(calculation), "7.0 - 3.0 = 4.0")