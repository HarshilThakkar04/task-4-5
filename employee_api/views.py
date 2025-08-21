from rest_framework import status, viewsets
from rest_framework.decorators import api_view, action
from rest_framework.response import Response
from .models import Department, Employee, LeaveApplication
from .serializers import DepartmentSerializer, EmployeeSerializer, LeaveApplicationSerializer, SalaryCalculationSerializer
from django.db.models import Count, Q

# 1. POST API to create a department
@api_view(['POST'])
def create_department(request):
    serializer = DepartmentSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# 2. POST API to create an employee
@api_view(['POST'])
def create_employee(request):
    serializer = EmployeeSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# 3. POST API to set base salary for an employee
@api_view(['POST'])
def set_base_salary(request):
    try:
        employee_id = request.data.get('employeeId')
        base_salary = request.data.get('baseSalary')
        
        if not employee_id or not base_salary:
            return Response({"error": "Both employeeId and baseSalary are required"}, 
                            status=status.HTTP_400_BAD_REQUEST)
        
        employee = Employee.objects.get(id=employee_id)
        employee.baseSalary = base_salary
        employee.save()
        
        return Response(EmployeeSerializer(employee).data, status=status.HTTP_200_OK)
    except Employee.DoesNotExist:
        return Response({"error": "Employee not found"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

# 4. UPDATE API to increase leave count for given month and year
@api_view(['PUT'])
def update_leave_count(request):
    try:
        employee_id = request.data.get('employeeId')
        month = request.data.get('month')
        year = request.data.get('year')
        leaves = request.data.get('leaves')
        
        if not all([employee_id, month, year, leaves]):
            return Response({"error": "employeeId, month, year, and leaves are required"}, 
                            status=status.HTTP_400_BAD_REQUEST)
        
        # Check if employee exists
        employee = Employee.objects.get(id=employee_id)
        
        # Get or create leave application
        leave_app, created = LeaveApplication.objects.get_or_create(
            employeeId=employee,
            month=month,
            year=year,
            defaults={'leaves': leaves}
        )
        
        if not created:
            leave_app.leaves = leaves
            leave_app.save()
        
        return Response(LeaveApplicationSerializer(leave_app).data, status=status.HTTP_200_OK)
    except Employee.DoesNotExist:
        return Response({"error": "Employee not found"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

# 5. POST API to calculate payable salary
@api_view(['POST'])
def calculate_salary(request):
    serializer = SalaryCalculationSerializer(data=request.data)
    if serializer.is_valid():
        employee_id = serializer.validated_data['employeeId']
        month = serializer.validated_data['month']
        year = serializer.validated_data['year']
        
        try:
            employee = Employee.objects.get(id=employee_id)
            base_salary = employee.baseSalary
            
            try:
                leave_app = LeaveApplication.objects.get(
                    employeeId=employee,
                    month=month,
                    year=year
                )
                leaves = leave_app.leaves
            except LeaveApplication.DoesNotExist:
                leaves = 0
            
            # Calculate payable salary: (Base salary) - (No of leaves * (Base salary/25))
            deduction = leaves * (base_salary / 25)
            payable_salary = base_salary - deduction
            
            return Response({
                "employeeId": employee_id,
                "name": employee.name,
                "month": month,
                "year": year,
                "baseSalary": base_salary,
                "leaves": leaves,
                "payableSalary": payable_salary
            }, status=status.HTTP_200_OK)
        except Employee.DoesNotExist:
            return Response({"error": "Employee not found"}, status=status.HTTP_404_NOT_FOUND)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# 6. GET API to find high earners in a department
@api_view(['GET'])
def high_earners_by_department(request):
    department_id = request.query_params.get('departmentId')
    if not department_id:
        return Response({"error": "departmentId is required"}, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        department = Department.objects.get(id=department_id)
        
        # Get all employees in the department
        employees = Employee.objects.filter(departmentId=department)
        
        # Get unique base salaries and sort in descending order
        unique_salaries = sorted(set(employees.values_list('baseSalary', flat=True)), reverse=True)
        
        # Get top 3 unique salaries (or less if there are fewer than 3)
        top_salaries = unique_salaries[:3] if len(unique_salaries) >= 3 else unique_salaries
        
        # Get employees with these top salaries
        high_earners = employees.filter(baseSalary__in=top_salaries)
        
        return Response(EmployeeSerializer(high_earners, many=True).data, status=status.HTTP_200_OK)
    except Department.DoesNotExist:
        return Response({"error": "Department not found"}, status=status.HTTP_404_NOT_FOUND)

# 7. GET API to find high earners in a specific month
@api_view(['GET'])
def high_earners_by_month(request):
    month = request.query_params.get('month')
    year = request.query_params.get('year')
    
    if not month or not year:
        return Response({"error": "Both month and year are required"}, status=status.HTTP_400_BAD_REQUEST)
    
    # Get all leave applications for the specified month and year
    leave_apps = LeaveApplication.objects.filter(month=month, year=year)
    
    # Calculate payable salary for each employee
    employee_salaries = []
    for leave_app in leave_apps:
        employee = leave_app.employeeId
        base_salary = employee.baseSalary
        leaves = leave_app.leaves
        
        # Calculate payable salary
        deduction = leaves * (base_salary / 25)
        payable_salary = base_salary - deduction
        
        employee_salaries.append({
            "employee": employee,
            "payable_salary": payable_salary
        })
    
    # Sort by payable salary in descending order
    employee_salaries.sort(key=lambda x: x["payable_salary"], reverse=True)
    
    # Get unique payable salaries
    unique_salaries = []
    seen_salaries = set()
    for item in employee_salaries:
        if item["payable_salary"] not in seen_salaries:
            unique_salaries.append(item)
            seen_salaries.add(item["payable_salary"])
    
    # Get top 3 unique salaries (or less if there are fewer than 3)
    top_earners = unique_salaries[:3] if len(unique_salaries) >= 3 else unique_salaries
    
    # Return the employees with their payable salaries
    result = [{
        "id": item["employee"].id,
        "name": item["employee"].name,
        "departmentId": item["employee"].departmentId.id,
        "departmentName": item["employee"].departmentId.name,
        "baseSalary": item["employee"].baseSalary,
        "leaves": leave_apps.get(employeeId=item["employee"]).leaves,
        "payableSalary": item["payable_salary"]
    } for item in top_earners]
    
    return Response(result, status=status.HTTP_200_OK)

# 8. GET API to list all departments
@api_view(['GET'])
def list_departments(request):
    departments = Department.objects.all()
    return Response(DepartmentSerializer(departments, many=True).data, status=status.HTTP_200_OK)