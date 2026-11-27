====================================================================
              DEMANDWISE - Product Demand Estimator
====================================================================

1. PROJECT OVERVIEW
-------------------
DemandWise is a terminal-based Python application that uses historical
weekly product sales data to estimate future demand with a Simple Moving
Average, compares predicted demand against actual sales, and suggests a
reorder quantity based on current stock and safety stock.

2. PROJECT STRUCTURE
--------------------
DemandWise/
  |-- main.py          Main Python program (menu, logic, CSV handling)
  |-- products.csv     Product catalog (ID, name, current stock, safety stock)
  |-- sales_data.csv   Historical weekly sales quantities for each product
  |-- README.txt       Project documentation and formula explanations

3. HOW TO RUN
-------------
Open the DemandWise folder in VS Code and run in the terminal:

    python main.py

No external packages are required. The project uses only Python's
built-in csv and os modules.

4. FORMULAS USED
----------------
A) Simple Moving Average (Demand Estimation):
   Moving Average = (Sum of last N sales values) / N
   Default window N = 5 weeks.
   Example: (42 + 48 + 45 + 51 + 49) / 5 = 47 units

B) Prediction Error (Predicted vs Actual Comparison):
   The previous N weeks are used to predict the latest week's sales,
   then compared against the actual sales of that latest week:
   Difference       = |Actual Demand - Predicted Demand|
   Prediction Error = (Difference / Actual Demand) * 100

C) Reorder Quantity:
   Reorder Quantity = Estimated Demand + Safety Stock - Current Stock
   - Estimated Demand: Expected sales for the upcoming period (rounded
     to the nearest whole unit).
   - Safety Stock    : Extra buffer stock kept to prevent stockouts when
     demand suddenly increases or deliveries are delayed.
   - Current Stock   : Units currently available in inventory.
   If the result is 0 or negative, current stock already covers both
   expected demand and safety buffer, so "No reorder required." is shown.

5. PYTHON CONCEPTS DEMONSTRATED
-------------------------------
- Variables and basic data types (int, float, str, bool)
- Lists and dictionaries for storing products and sales records
- Modular functions for each task
- Loops (while, for) and conditional statements (if-elif-else)
- CSV file reading and appending (csv.DictReader, csv.writer)
- Input validation (empty checks, negative number checks, valid IDs)
- Exception handling (try-except for ValueError, FileNotFoundError, etc.)
