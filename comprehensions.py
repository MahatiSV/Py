# Comprehensions provide a concise way to create collections.

# This is particularly useful in Python projects.

# traditional way using a for loop
squared_traditional = []
for x in numbers:
    squared_traditional.append(x ** 2)
print(squared_traditional)  # Output: [1, 4, 9, 16, 25]
# Example 1: List comprehension
numbers = [1, 2, 3, 4, 5]
squared = [x ** 2 for x in numbers]
print(squared)  # Output: [1, 4, 9, 16, 25] 

# Example 2: Dictionary comprehension
squared_dict = {x: x ** 2 for x in numbers} 
print(squared_dict)  # Output: {1: 1, 2: 4, 3: 9, 4: 16, 5: 25}

# Example 3: Set comprehension
squared_set = {x ** 2 for x in numbers}
print(squared_set)  # Output: {1, 4, 9, 16, 25}

# Example 4: Generator comprehension
# Unlike a list comprehension, a generator expression produces values 
# lazily rather than building the entire collection immediately.
squared_gen = (x ** 2 for x in numbers)
print(list(squared_gen))  # Output: [1, 4, 9, 16, 25]

# Example 5: Conditional list comprehension
even_squares = [x ** 2 for x in numbers if x % 2 == 0]
print(even_squares)  # Output: [4, 16]

# Example 6: Nested list comprehension
matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
flattened = [num for row in matrix for num in row]
print(flattened)  # Output: [1, 2, 3, 4, 5, 6, 7, 8, 9]

# Example 7: Conditional dictionary comprehension
even_squares_dict = {x: x ** 2 for x in numbers if x % 2 == 0}
print(even_squares_dict)  # Output: {2: 4, 4: 16}   