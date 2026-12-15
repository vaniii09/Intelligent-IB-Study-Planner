from logic import calculate_priority
from datetime import date, timedelta

# S01: HL priority calculation

# Set deadline to two days from today
deadline = (date.today() + timedelta(days=2)).strftime("%Y-%m-%d")

# Test inputs
estimated_hours = 4
level = "HL"

# Run the function
result = calculate_priority(deadline, estimated_hours, level)

print("Test: S01 - HL Priority Calculation")
print("Subject level:", level)
print("Estimated hours:", estimated_hours)
print("Deadline:", deadline)
print("Expected result: 2.00")
print("Actual result:", result)

if result == 2.00:
    print("RESULT: PASS")
else:
    print("RESULT: FAIL")


# S02: SL priority calculation

# Set deadline to two days from today
deadline = (date.today() + timedelta(days=2)).strftime("%Y-%m-%d")

# Test inputs
estimated_hours = 4
level = "SL"

# Run the function
result = calculate_priority(deadline, estimated_hours, level)

print("Test: S02 - SL Priority Calculation")
print("Subject level:", level)
print("Estimated hours:", estimated_hours)
print("Deadline:", deadline)
print("Expected result: 1.33")
print("Actual result:", result)

if result == 1.33:
    print("RESULT: PASS")
else:
    print("RESULT: FAIL")


# S03: Due today (boundary test)
# Set deadline to today 
deadline = date.today().strftime("%Y-%m-%d")

# Test inputs
estimated_hours = 4
level = "HL"

# Run the actual priority calculation function
result = calculate_priority(deadline, estimated_hours, level)

# Display test information
print("Test: S03 - Due Today (Boundary Test)")
print("Subject level:", level)
print("Estimated hours:", estimated_hours)
print("Deadline:", deadline)
print("Expected result: 6.00")
print("Actual result:", result)

# Check whether the actual result matches the expected result
if result == 6.00:
    print("RESULT: PASS")
else:
    print("RESULT: FAIL")


# S04: Overdue task (boundary test)
# Set deadline to two days ago
deadline = (date.today() - timedelta(days=2)).strftime("%Y-%m-%d")

# Test inputs
estimated_hours = 4
level = "HL"

# Run the function
result = calculate_priority(deadline, estimated_hours, level)

print("Test: S04 - Overdue Task (Boundary Test)")
print("Subject level:", level)
print("Estimated hours:", estimated_hours)
print("Deadline:", deadline)
print("Expected result: 12.00")
print("Actual result:", result)

if result == 12.00:
    print("RESULT: PASS")
else:
    print("RESULT: FAIL")

# S05: Small workload / rounding (boundary test)

from logic import calculate_priority
from datetime import date, timedelta

# Set deadline to tomorrow
deadline = (date.today() + timedelta(days=1)).strftime("%Y-%m-%d")

# Test inputs
estimated_hours = 0.1
level = "SL"

# Run the function
result = calculate_priority(deadline, estimated_hours, level)

print("Test: S05 - Small Workload / Rounding (Boundary Test)")
print("Subject level:", level)
print("Estimated hours:", estimated_hours)
print("Deadline:", deadline)
print("Expected result: 0.05")
print("Actual result:", result)

if result == 0.05:
    print("RESULT: PASS")
else:
    print("RESULT: FAIL")