# Employee Management System

A Django REST API-based employee management system that handles departments, employees, leave applications, and salary calculations.

## Features

- **Department Management**: Create and manage departments
- **Employee Management**: Add employees with base salaries
- **Leave Tracking**: Track employee leaves by month and year
- **Salary Calculation**: Calculate payable salary based on leaves
- **High Earners Analysis**: Find top earners by department and month

## API Endpoints

### 1. Create Department
- **POST** `/api/departments/create/`
- **Body**: `{"name": "Department Name"}`

### 2. Create Employee
- **POST** `/api/employees/create/`
- **Body**: `{"name": "Employee Name", "baseSalary": 50000, "departmentId": "department-uuid"}`

### 3. Set Base Salary
- **POST** `/api/employees/set-salary/`
- **Body**: `{"employeeId": 1, "baseSalary": 60000}`

### 4. Update Leave Count
- **PUT** `/api/leaves/update/`
- **Body**: `{"employeeId": 1, "month": "January", "year": "2024", "leaves": 3}`

### 5. Calculate Payable Salary
- **POST** `/api/salary/calculate/`
- **Body**: `{"employeeId": 1, "month": "January", "year": "2024"}`

### 6. High Earners by Department
- **GET** `/api/departments/high-earners/?departmentId=department-uuid`

### 7. High Earners by Month
- **GET** `/api/month/high-earners/?month=January&year=2024`

### 8. List All Departments
- **GET** `/api/departments/`

## Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd employee_management
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run migrations**
   ```bash
   python manage.py migrate
   ```

4. **Start the development server**
   ```bash
   python manage.py runserver
   ```

5. **Access the API**
   - Base URL: `http://127.0.0.1:8000/api/`
   - Admin: `http://127.0.0.1:8000/admin/`

## Database Schema

- **Department**: id (UUID), name
- **Employee**: id, name, baseSalary, departmentId (FK)
- **LeaveApplication**: employeeId (FK), month, year, leaves

## Salary Calculation Formula

Payable Salary = Base Salary - (Number of Leaves × (Base Salary ÷ 25))

## Technologies Used

- **Backend**: Django 5.1.6
- **API**: Django REST Framework 3.15.0
- **Database**: SQLite3
- **Language**: Python 3.x

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is open source and available under the [MIT License](LICENSE).
