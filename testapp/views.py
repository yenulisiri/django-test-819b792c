from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Calculation
from .serializers import CalculationSerializer
from rest_framework import permissions


class CalculationAPIView(APIView):
    """
    API view for performing and retrieving calculations.
    """
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """
        Perform a calculation.
        """
        serializer = CalculationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        """
        Retrieve all calculations.
        """
        calculations = Calculation.objects.all()
        serializer = CalculationSerializer(calculations, many=True)
        return Response(serializer.data)


class CalculationDetailAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, pk):
        """
        Retrieve a specific calculation.
        """
        try:
            calculation = Calculation.objects.get(pk=pk)
        except Calculation.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        serializer = CalculationSerializer(calculation)
        return Response(serializer.data)

    def delete(self, request, pk):
        """
        Delete a specific calculation.
        """
        try:
            calculation = Calculation.objects.get(pk=pk)
        except Calculation.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        calculation.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)