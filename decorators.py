from functools import wraps

def my_decorator(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print("Function started")
        result = func(*args, **kwargs)
        print("Function completed")
        return result

    return wrapper

@my_decorator
def calculate(a, b, operation="add"):
    """Performs a calculation based on the specified operation.

    Args:
        a (int): The first number.
        b (int): The second number.
        operation (str, optional): The operation to perform. Defaults to "add".

    Returns:
        int: The result of the calculation.
    """
    if operation == "add":
        return a + b
    elif operation == "multiply":
        return a * b

print(calculate(10, 20))
print(calculate(10, 20, operation="multiply"))