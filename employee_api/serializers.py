from rest_framework import serializers
from .models import Department, Employee, LeaveApplication
import uuid

class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ['id', 'name']
        read_only_fields = ['id']
    
    def create(self, validated_data):
        validated_data['id'] = str(uuid.uuid4())  # Generate UUID
        return super().create(validated_data)

class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = ['id', 'name', 'baseSalary', 'departmentId']
        read_only_fields = ['id']

class LeaveApplicationSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeaveApplication
        fields = ['employeeId', 'month', 'year', 'leaves']

class SalaryCalculationSerializer(serializers.Serializer):
    employeeId = serializers.IntegerField()
    month = serializers.CharField(max_length=20)
    year = serializers.CharField(max_length=4)
    
    def validate(self, data):
        try:
            employee = Employee.objects.get(id=data['employeeId'])
        except Employee.DoesNotExist:
            raise serializers.ValidationError("Employee does not exist")
        return data