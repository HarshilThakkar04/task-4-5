from django.db import models

class Department(models.Model):
    id = models.CharField(primary_key=True, max_length=36)  # UUID string
    name = models.CharField(max_length=100)
    
    def __str__(self):
        return self.name

class Employee(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=100)
    baseSalary = models.IntegerField(default=0)
    departmentId = models.ForeignKey(Department, on_delete=models.CASCADE)
    
    def __str__(self):
        return self.name

class LeaveApplication(models.Model):
    employeeId = models.ForeignKey(Employee, on_delete=models.CASCADE)
    month = models.CharField(max_length=20)
    year = models.CharField(max_length=4)
    leaves = models.IntegerField(default=0)
    
    class Meta:
        unique_together = ('employeeId', 'month', 'year')
    
    def __str__(self):
        return f"{self.employeeId.name} - {self.month} {self.year}"
    
    def calculate_payable_salary(self):
        """Calculate payable salary based on the equation: (Base salary) - (No of leaves * (Base salary/25))"""
        base_salary = self.employeeId.baseSalary
        deduction = self.leaves * (base_salary / 25)
        return base_salary - deduction