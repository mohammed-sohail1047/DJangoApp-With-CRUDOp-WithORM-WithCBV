# from urllib import request
from email import errors
from datetime import datetime
from urllib import request
from django.db import IntegrityError
from django.shortcuts import redirect, render
# from django.contrib.auth.hashers import make_password
from django.views import View
from django.contrib import messages
from re import match
import re 
from .models import Department, Employee

# Create your views here.

# ...existing code...
class ValidationsCls:
    @staticmethod
    def Validations(data, is_edit=False):
        errors = {}

        emp_id = data.get('EmpID')
        if not emp_id:
            errors['EmpID'] = "*Employee ID is required."
        elif not str(emp_id).isdigit():
            errors['EmpID'] = "*Employee ID must be numeric."
        elif not is_edit and Employee.objects.filter(EmpID=emp_id).exists():
            errors['EmpID'] = "*Employee ID already exists."

        ename = (data.get('Ename') or '').strip()
        if not ename:
            errors['Ename'] = "*Employee Name is required."
        elif match(r'^[A-Za-z ]+$', ename) is None:
            errors['Ename'] = "*Employee Name must contain only letters and spaces."

        password = data.get('Password') or ''
        if not password:
            errors['Password'] = "*Password is required."

        gender = data.get('Gender')
        if not gender or gender == "0":
            errors['Gender'] = "*Please select a Gender."
        elif gender not in ['Male', 'Female', 'Other']:
            errors['Gender'] = "*Invalid Gender selection."

        dob_str = data.get('DOB')
        if not dob_str:
            errors['DOB'] = "*Date of Birth is required."
        else:
            try:
                from datetime import datetime
                dob = datetime.strptime(dob_str, '%Y-%m-%d')
                if dob >= datetime.now():
                    errors['DOB'] = "*Date of Birth must be in the past."
            except ValueError:
                errors['DOB'] = "*Invalid Date of Birth format."

        phone = data.get('Phone') or ''
        if not phone:
            errors['Phone'] = "*Phone number is required."
        elif re.match(r'^\+?\d{10,15}$', phone) is None:
            errors['Phone'] = "*Invalid phone number format."

        email = data.get('Email') or ''
        if not email:
            errors['Email'] = "*Email is required."
        elif match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[A-Za-z]{2,}$', email) is None:
            errors['Email'] = "*Invalid email format."

        salary = data.get('Salary') or ''
        if not salary:
            errors['Salary'] = "*Salary is required."
        elif re.match(r'^\d+(\.\d{1,2})?$', salary) is None:
            errors['Salary'] = "*Salary must be a valid number."

        if not data.get('Address'):
            errors['Address'] = "*Address is required."

        dept_value = data.get('Department')
        if not dept_value or dept_value == "0":
            errors['Department'] = "*Please select a Department."
        else:
            try:
                dept_no = int(dept_value)
                if not Department.objects.filter(DeptNo=dept_no).exists():
                    errors['Department'] = "*Selected Department does not exist."
            except (ValueError, TypeError):
                errors['Department'] = "*Invalid Department value."

        return errors
# ...existing code...


# class HomeView(View):
#     def get(self, request):
#         empList = Employee.objects.select_related('DeptNo').all()
#         return render(request, 'home.html', {'empList': empList,})
    
class HomeView(View):
    def get(self, request):
        # Fetch all employees fresh from DB, including related department to avoid extra queries
        empList = Employee.objects.select_related('DeptNo').all().order_by('-EmpID')  # latest entries first
        return render(request, 'home.html', {'empList': empList})

# class CreateView(View):

#     def get(self, request):
#         # Show the form
#         deptList = Department.objects.all()
#         return render(request, 'create.html', {'deptList': deptList})

#     def post(self, request):
#         print("POST method called")
        
#         action = request.POST.get("action")
#         print("ACTION VALUE:", action)

#         if action == "Cancel":
#             return redirect('home')

#         if action == "Register":
#             deptList = Department.objects.all()

#             # Run validations
#             errors = ValidationsCls.Validations(request.POST)
#             if errors:
#                 return render(request, 'create.html', {
#                     'errors': errors,
#                     'deptList': deptList,
#                     'old': request.POST
#                 })

#             # Fetch department safely
#             try:
#                 dept_no = int(request.POST.get("Department"))
#                 dept = Department.objects.get(DeptNo=dept_no)
#             except (Department.DoesNotExist, ValueError, TypeError):
#                 return render(request, 'create.html', {
#                     'errors': {'Department': 'Selected department does not exist.'},
#                     'deptList': deptList,
#                     'old': request.POST
#                 })

#             # Create employee
#             try:
#                 Employee.objects.create(
#                     EmpID=request.POST.get("EmpID"),
#                     Ename=request.POST.get("Ename"),
#                     Password=make_password(request.POST.get("Password")),
#                     Gender=request.POST.get("Gender"),
#                     DOB=request.POST.get("DOB"),
#                     Phone=request.POST.get("Phone"),
#                     Email=request.POST.get("Email"),
#                     Salary=request.POST.get("Salary"),
#                     Address=request.POST.get("Address"),
#                     DeptNo=dept
#                 )
#                 # After successful insert, redirect to home to see fresh data
#                 return redirect('home')

#             except IntegrityError as e:
#                 return render(request, 'create.html', {
#                     'errors': {'EmpID': 'Employee ID already exists!'},
#                     'deptList': deptList,
#                     'old': request.POST
#                 })

#             except Exception as e:
#                 return render(request, 'create.html', {
#                     'errors': {'general': str(e)},
#                     'deptList': deptList,
#                     'old': request.POST
#                 })

#         # Fallback redirect
#         return redirect('home')

class CreateView(View):
    def get(self, request):
        deptList = Department.objects.all()
        return render(request, 'create.html', {'deptList': deptList})

    def post(self, request):
        action = request.POST.get("action")

        if action == "Cancel":
            return redirect('home')

        if action == "Register":
            deptList = Department.objects.all()

            # 1️⃣ Run your validations
            errors = ValidationsCls.Validations(request.POST)
            if errors:
                return render(request, 'create.html', {
                    'errors': errors,
                    'deptList': deptList,
                    'old': request.POST
                })

            # 2️⃣ Fetch Department safely
            try:
                dept_no = int(request.POST.get("Department"))
                dept = Department.objects.get(DeptNo=dept_no)
            except (Department.DoesNotExist, ValueError, TypeError):
                return render(request, 'create.html', {
                    'errors': {'Department': 'Selected department does not exist.'},
                    'deptList': deptList,
                    'old': request.POST
                })

            # 3️⃣ Insert Employee safely
            try:
                Employee.objects.create(
                    EmpID=request.POST.get("EmpID"),
                    Ename=request.POST.get("Ename"),
                    Password=request.POST.get("Password")[:128],  # truncate to avoid 1406 error
                    Gender=request.POST.get("Gender"),
                    DOB=request.POST.get("DOB"),
                    Phone=request.POST.get("Phone"),
                    Email=request.POST.get("Email"),
                    Salary=request.POST.get("Salary"),
                    Address=request.POST.get("Address"),
                    DeptNo=dept
                )

                # ✅ Success message
                messages.success(request, "Employee created successfully!")
                
                return redirect('create')

                # 4️⃣ Redirect to HomeView (fresh data will be shown)
                # return render(request, 'create.html', {'deptList': deptList,})

            except IntegrityError as e:
                return render(request, 'create.html', {
                    'errors': {'EmpID': 'Employee ID already exists!'},
                    'deptList': deptList,
                    'old': request.POST
                })

            except Exception as e:
                return render(request, 'create.html', {
                    'errors': {'general': str(e)},
                    'deptList': deptList,
                    'old': request.POST
                })

        # Default fallback
        return redirect('home')


class EditView(View):

    def get(self, request, EmpID):
        deptList = Department.objects.all()
        emp = Employee.objects.get(EmpID=EmpID)
        return render(request, 'edit.html', {
            'emp': emp,
            'deptList': deptList
        })

    def post(self, request, EmpID):
        print("POST METHOD HIT")
        print("POST DATA:", request.POST)   # ✅ NOW INSIDE CLASS

        if request.POST.get("action") == "Cancel":
            return redirect('home')

        if request.POST.get("action") == "Update":
            deptList = Department.objects.all()
            emp = Employee.objects.get(EmpID=EmpID)

            errors = ValidationsCls.Validations(request.POST, is_edit=True)
            print("VALIDATION ERRORS:", errors)
            if errors:
                return render(request, 'edit.html', {
                    'errors': errors,
                    'deptList': deptList,
                    'emp': emp,
                    'old': request.POST
                })

            try:
                dept_no = int(request.POST.get("Department"))
                dept = Department.objects.get(DeptNo=dept_no)
                print("DEPARTMENT FOUND:", dept)
            except (Department.DoesNotExist, ValueError, TypeError):
                # print("DEPARTMENT ERROR:", e)
                return render(request, 'edit.html', {
                    'errors': {'DeptNo': 'Invalid department selected'},
                    'deptList': deptList,
                    'emp': emp,
                    'old': request.POST
                })

            emp.Ename = request.POST.get("Ename")
            emp.Password = request.POST.get("Password")  # plain text as you want
            emp.Gender = request.POST.get("Gender")
            emp.DOB = request.POST.get("DOB")
            emp.Phone = request.POST.get("Phone")
            emp.Email = request.POST.get("Email")
            emp.Salary = request.POST.get("Salary")
            emp.Address = request.POST.get("Address")
            emp.DeptNo = dept
            emp.save()

            messages.success(request, "Employee updated successfully!")
            return redirect('edit', EmpID=EmpID)

        return redirect('home')

    
# class EditView(View):

#     def get(self, request, EmpID):
#         deptList = Department.objects.all()
#         emp = Employee.objects.get(EmpID=EmpID)
#         return render(request, 'edit.html', {
#             'emp': emp,
#             'deptList': deptList
#         })

# def post(self, request, EmpID):

#     if request.POST.get("action") == "Cancel":
#         return redirect('home')

#     if request.POST.get("action") == "Update":
#         deptList = Department.objects.all()
#         dept = Department.objects.get(DeptNo=request.POST.get("DeptNo"))
#         emp = Employee.objects.get(EmpID=EmpID)

#         errors = ValidationsCls.Validations(request.POST)
#         if errors:
#             return render(request, 'edit.html', {
#                 'errors': errors,
#                 'deptList': deptList,
#                 'emp': emp,
#                 'old': request.POST
#             })

#         try:
#             dept_no = int(request.POST.get("DeptNo"))
#             dept = Department.objects.get(DeptNo=dept_no)
#         except (Department.DoesNotExist, ValueError, TypeError):
#             return render(request, 'edit.html', {
#                 'errors': {'DeptNo': 'Invalid department selected'},
#                 'deptList': deptList,
#                 'emp': emp,
#                 'old': request.POST
#             })

#         emp.Ename = request.POST.get("Ename")
#         emp.Password = request.POST.get("Password")
#         emp.Gender = request.POST.get("Gender")
#         emp.DOB = request.POST.get("DOB")
#         emp.Phone = request.POST.get("Phone")
#         emp.Email = request.POST.get("Email")
#         emp.Salary = request.POST.get("Salary")
#         emp.Address = request.POST.get("Address")
#         emp.DeptNo = dept
#         emp.save()

#         messages.success(request, "Employee updated successfully!")
#         return redirect('home')

#     return redirect('home')


class DeleteView(View):
    def get(self, request,EmpID):
        # if request.method == 'POST':
        depList = Department.objects.all()
        emp = Employee.objects.get(EmpID=EmpID)
        return render(request, 'delete.html', { 'emp': emp, 'deptList': depList })
        
    
    def post(self, request,EmpID):
        if request.POST.get("action") == "Delete":
            emp = Employee.objects.get(EmpID=EmpID)
            emp.delete()
        return redirect('home')
        
    
class pagenotfoundView(View):
    def get(self, request,exception):
        return render(request, 'pagenotfound.html', {'exception': exception}, status=404)
    
class ExceptionView(View):
    def get(self, request, exception):
        return render(request, 'exception.html', {'exception': exception},status=500)
    

    

















# Functions-Based views:
#     1. Add an import:  from . import views
#     2. Add a URL to urlpatterns:  path('', views.home, name='home')

# Class-Based views:
#     1. Add an import:  from .views import Home
#     2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
# Including another URLconf:
#     1. Import the include() function: from django.urls import include, path   
#     2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
