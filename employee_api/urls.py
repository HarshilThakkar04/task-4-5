from django.urls import path
from . import views

urlpatterns = [
    # 1. POST API to create a department
    path('departments/create/', views.create_department, name='create_department'),
    
    # 2. POST API to create an employee
    path('employees/create/', views.create_employee, name='create_employee'),
    
    # 3. POST API to set base salary for an employee
    path('employees/set-salary/', views.set_base_salary, name='set_base_salary'),
    
    # 4. UPDATE API to increase leave count
    path('leaves/update/', views.update_leave_count, name='update_leave_count'),
    
    # 5. POST API to calculate payable salary
    path('salary/calculate/', views.calculate_salary, name='calculate_salary'),
    
    # 6. GET API to find high earners in a department
    path('departments/high-earners/', views.high_earners_by_department, name='high_earners_by_department'),
    
    # 7. GET API to find high earners in a specific month
    path('month/high-earners/', views.high_earners_by_month, name='high_earners_by_month'),
    
    # 8. GET API to list all departments
    path('departments/', views.list_departments, name='list_departments'),
]