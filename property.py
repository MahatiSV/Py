class Employee:

    def __init__(self, salary):
        self.salary = salary

    @property
    def salary(self):
        return self._salary # using the private attribute _salary to store the actual salary value because the property allows controlled access

    @salary.setter
    def salary(self, value):
        if value < 0:
            raise ValueError("Salary cannot be negative")

        self._salary = value # using the private attribute _salary to store the actual salary value because the property, setter allows controlled access
        # What happens if we use self.salary = value inside the setter?
        # It causes infinite recursion.
        # That's why we use:
        # self._salary = value
        # This updates the underlying instance attribute directly.

emp = Employee(5000) # Create an Employee instance with an initial salary of 5000
emp.salary = 6000 # use the setter to update the salary
print("Salary:", emp.salary) # use the getter to retrieve the salary
try:
    emp.salary = -1000  # This will raise a ValueError: Salary cannot be negative
except ValueError as e:
    print(e)


class Employee:
    @property
    def salary(self):
        return 50000


emp = Employee()

emp.__dict__["salary"] = 90000 # Directly modifying the instance dictionary to set the salary value

print(emp.salary) # yet property still returns 50000 because the property method overrides the instance dictionary value, property takes precedence over the instance dictionary