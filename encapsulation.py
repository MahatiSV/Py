# class BankAccount:

#     def __init__(self, balance):
#         if balance < 0:
#             raise ValueError("Initial balance cannot be negative")
#         self.__balance = balance

#     def deposit(self, amount):
#         # Add amount to balance
#         if amount > 0:
#             self.__balance += amount
#         else:
#             raise ValueError("Deposit amount must be positive")

#     def withdraw(self, amount):
#         if amount <= 0:
#             raise ValueError("Withdrawal amount must be positive")

#         if amount > self.__balance:
#             raise ValueError("Insufficient balance")

#         self.__balance -= amount

#     def get_balance(self):
#         # Return balance
#         return self.__balance

# account = BankAccount(1000)
# # account = BankAccount(-5000)  # This will create an account with a negative balance, which might not be desired in a real-world scenario
# account.deposit(500)
# # print(account.balance)  # This will raise an AttributeError because __balance is private
# # print(account.__balance)  # This will raise an AttributeError because __balance is private
# # print(BankAccount.__balance)  # This will raise an AttributeError because __balance is private
# print(account.get_balance())  # 1500
# print(account._BankAccount__balance) # Accessing the private variable using name mangling
# print(account.__dict__) # Shows the internal dictionary of the account object, including the mangled private variable _BankAccount__balance

# account.withdraw(200)
# print(account.get_balance())  # 1300



# def outer():
#     print("Outer started")

#     def inner():
#         print("Inner executed")

#     print("Outer finished")

#     return inner


# result = outer()

# print("Now calling returned function")

# result()

# def my_decorator(func):
#     def wrapper():
#         print("Before execution")
#         func()
#         print("After execution")

#     return wrapper

# @my_decorator
# def greet():
#     print("Hello")

# greet()                         # is equivalent to my_decorator(greet)()

# greet1 = my_decorator(greet)
# greet1()


# def my_decorator(func):

#     def wrapper(*args, **kwargs):
#         print("Before execution")

#         result = func(*args, **kwargs)

#         print("After execution")

#         return result

#     return wrapper

# @my_decorator
# def greet(name):
#     return f"Hello {name}"


# print(greet("John"))



class Document:

    category = "General"

    def __init__(self, title):
        self.title = title

    def display(self):
        return Document.category

    @classmethod
    def change_category(cls, category):
        cls.category = category

    @staticmethod
    def is_valid_title(title):
        return isinstance(title, str) and len(title) > 0

doc = Document("Python")

print(doc.display())

Document.change_category("Technical")

print(doc.category)

print(Document.is_valid_title("LangChain"))