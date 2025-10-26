from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation


class CalculationSerializer(serializers.ModelSerializer):
    """
    Serializer for the Calculation model.
    """

    class Meta:
        model = Calculation
        fields = ['id', 'num1', 'num2', 'operation', 'result', 'timestamp']
        read_only_fields = ['id', 'result', 'timestamp']

    def validate(self, data):
        """
        Validate the input data.
        """
        num1 = data.get('num1')
        num2 = data.get('num2')
        operation = data.get('operation')

        if not all([num1 is not None, num2 is not None, operation]):
            raise serializers.ValidationError("All fields (num1, num2, operation) are required.")

        if operation == '/' and num2 == 0:
            raise serializers.ValidationError("Division by zero is not allowed.")

        return data

    def create(self, validated_data):
        """
        Perform the calculation and save the result.
        """
        num1 = validated_data['num1']
        num2 = validated_data['num2']
        operation = validated_data['operation']

        if operation == '+':
            result = num1 + num2
        elif operation == '-':
            result = num1 - num2
        elif operation == '*':
            result = num1 * num2
        elif operation == '/':
            result = num1 / num2
        else:
            raise serializers.ValidationError("Invalid operation.")

        validated_data['result'] = result
        return Calculation.objects.create(**validated_data)