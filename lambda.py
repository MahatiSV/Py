# lambda function examples
# Example 1: Simple addition
add = lambda x, y: x + y
print(add(5, 3))  # Output: 8


# list comprehension with lambda
numbers = [1, 2, 3, 4, 5]
# map(): This function applies a lambda expression to each element and returns a map object. 
# It can be converted to a list using list().
squared = list(map(lambda x: x ** 2, numbers))
print(squared)  # Output: [1, 4, 9, 16, 25]

# Example 2: Filtering even numbers
# filter(): This function applies a lambda expression to each element and returns only those elements for which the lambda returns True.
even_numbers = list(filter(lambda x: x % 2 == 0, numbers))
print(even_numbers)  # Output: [2, 4]

# Example 3: Sorting a list of tuples by the second element
tuples = [(1, 'one'), (3, 'three'), (2, 'two')]
sorted_tuples = sorted(tuples, key=lambda x: x[1])
print(sorted_tuples)  # Output: [(1, 'one'), (3, 'three'), (2, 'two')]

# returning multiple values from a lambda
multiple = lambda x, y: (x + y, x * y)
print(multiple(5, 3))  # Output: (8, 15)