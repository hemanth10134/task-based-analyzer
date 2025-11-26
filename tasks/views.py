from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import TaskSerializer
from .scoring import analyze_tasks

class AnalyzeTasksView(APIView):
    """
    Endpoint: POST /api/tasks/analyze/
    Accepts a list of tasks, scores them, and returns the sorted list.
    """
    def post(self, request):
        # 1. Validate Input Data using the Serializer
        # 'many=True' tells Django we are expecting a LIST of tasks, not just one.
        serializer = TaskSerializer(data=request.data, many=True)
        
        if serializer.is_valid():
            # 2. Get the validated data (list of dictionaries)
            tasks_data = serializer.validated_data
            
            # 3. Run your Scoring Algorithm
            sorted_tasks = analyze_tasks(tasks_data)
            
            # 4. Return the result
            return Response(sorted_tasks, status=status.HTTP_200_OK)
        
        # If data was bad (e.g. missing fields), return error
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class SuggestTasksView(APIView):
    """
    Endpoint: POST /api/tasks/suggest/
    Accepts a list of tasks and returns ONLY the top 3 suggestions.
    """
    def post(self, request):
        serializer = TaskSerializer(data=request.data, many=True)
        
        if serializer.is_valid():
            tasks_data = serializer.validated_data
            
            # Run algorithm
            sorted_tasks = analyze_tasks(tasks_data)
            
            # Take only the top 3
            top_3 = sorted_tasks[:3]
            
            return Response(top_3, status=status.HTTP_200_OK)
            
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
