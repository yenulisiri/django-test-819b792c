from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
import time


class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)  # Authenticate user
        self.calculation_list_url = reverse('calculation-list')

    def test_get_endpoint(self):
        """Test GET requests to API endpoints."""
        Calculation.objects.create(num1=5.0, num2=2.0, operation='+', result=7.0)
        response = self.client.get(self.calculation_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['num1'], 5.0)

    def test_post_endpoint(self):
        """Test POST requests to API endpoints."""
        data = {'num1': 10.0, 'num2': 5.0, 'operation': '+'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Calculation.objects.count(), 1)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.result, 15.0)

    def test_post_division_by_zero(self):
        """Test POST requests with invalid data."""
        data = {'num1': 10.0, 'num2': 0.0, 'operation': '/'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Division by zero is not allowed.', str(response.data))
        self.assertEqual(Calculation.objects.count(), 0)

    def test_get_calculation_detail(self):
        calculation = Calculation.objects.create(num1=20.0, num2=5.0, operation='-', result=15.0)
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['num1'], 20.0)
        self.assertEqual(response.data['num2'], 5.0)
        self.assertEqual(response.data['operation'], '-')
        self.assertEqual(response.data['result'], 15.0)

    def test_delete_calculation(self):
        calculation = Calculation.objects.create(num1=20.0, num2=5.0, operation='-', result=15.0)
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_calculation_detail_not_found(self):
        url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_addition_positive_numbers(self):
        """FR-ADD-POS-001: Successfully add two positive floating-point numbers"""
        data = {'num1': 5.75, 'num2': 3.25, 'operation': '+'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 9.0)
        self.assertEqual(type(response.data['result']), float)

    def test_addition_mixed_positive_negative(self):
        """FR-ADD-POS-002: Perform addition with mixed positive and negative floating-point numbers"""
        data = {'num1': 10.5, 'num2': -4.0, 'operation': '+'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 6.5)
        self.assertEqual(type(response.data['result']), float)

    def test_addition_reject_non_numeric(self):
        """FR-ADD-NEG-001: Reject non-numeric input for floating-point addition"""
        data = {'num1': "abc", 'num2': 1.0, 'operation': '+'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Enter a valid number.', str(response.data['num1']))

    def test_addition_reject_missing_parameter(self):
        """FR-ADD-NEG-002: Reject requests with missing required input parameters"""
        data = {'num1': 5.0, 'operation': '+'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('All fields (num1, num2, operation) are required.', str(response.data))

    def test_subtraction_positive_numbers(self):
        """P-SUB-001: Perform standard floating-point subtraction"""
        data = {'num1': 10.5, 'num2': 3.2, 'operation': '-'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 7.3)

    def test_subtraction_negative_and_zero(self):
        """P-SUB-002: Perform subtraction with negative numbers and zero operands"""
        data1 = {'num1': -5.0, 'num2': 0.0, 'operation': '-'}
        response1 = self.client.post(self.calculation_list_url, data1, format='json')
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response1.data['result'], -5.0)

        data2 = {'num1': 2.7, 'num2': -1.3, 'operation': '-'}
        response2 = self.client.post(self.calculation_list_url, data2, format='json')
        self.assertEqual(response2.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response2.data['result'], 4.0)

    def test_subtraction_reject_non_numeric(self):
        """N-SUB-001: Reject non-numeric operand types"""
        data = {'num1': "abc", 'num2': 5.0, 'operation': '-'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Enter a valid number.', str(response.data['num1']))

    def test_subtraction_reject_missing_parameter(self):
        """N-SUB-002: Reject requests with missing required operands"""
        data = {'num1': 10.0, 'operation': '-'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('All fields (num1, num2, operation) are required.', str(response.data))

    def test_multiplication_positive_numbers(self):
        """P001: Successfully multiply two positive floating-point numbers"""
        data = {'num1': 5.5, 'num2': 2.0, 'operation': '*'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 11.0)

    def test_multiplication_negative_by_zero(self):
        """P002: Successfully multiply a negative floating-point number by zero"""
        data = {'num1': -7.25, 'num2': 0.0, 'operation': '*'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 0.0)

    def test_multiplication_reject_non_numeric(self):
        """N001: Reject request with non-floating-point operand type"""
        data = {'num1': 5.5, 'num2': "invalid_string", 'operation': '*'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Enter a valid number.', str(response.data['num2']))

    def test_multiplication_reject_missing_parameter(self):
        """N002: Reject request with a missing required operand"""
        data = {'num1': 10.0, 'operation': '*'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('All fields (num1, num2, operation) are required.', str(response.data))

    def test_division_positive_numbers(self):
        """FR_DIV_POS_001: Perform standard floating-point division"""
        data = {'num1': 10.0, 'num2': 2.0, 'operation': '/'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)

    def test_division_negative_decimal(self):
        """FR_DIV_POS_002: Perform floating-point division with negative and decimal inputs"""
        data = {'num1': -7.5, 'num2': 2.5, 'operation': '/'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -3.0)

    def test_division_reject_division_by_zero(self):
        """FR_DIV_NEG_001: Reject division by zero"""
        data = {'num1': 10.0, 'num2': 0.0, 'operation': '/'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Division by zero is not allowed.', str(response.data))

    def test_division_reject_non_numeric(self):
        """FR_DIV_NEG_002: Reject non-numeric input for division operands"""
        data = {'num1': "invalid_num", 'num2': 2.0, 'operation': '/'}
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('Enter a valid number.', str(response.data['num1']))