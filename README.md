# DemandWise – Product Demand Estimator

DemandWise is a Python-based desktop application that estimates product demand using historical sales data and the Moving Average method.

## Features

- View available products and stock information.
- View historical weekly sales.
- Estimate future demand using Moving Average.
- Compare predicted and actual demand (core Python functionality).
- Calculate recommended reorder quantities.
- Generate product reports (core Python functionality).
- Store and manage sales records using CSV files.
- Input validation and exception handling.
- Desktop interface using Tkinter.

## Technologies Used

- Python
- Tkinter
- CSV File Handling
- Python Data Structures
- Moving Average Algorithm

## Project Structure

DemandWise/
- main.py
- products.csv
- sales_data.csv
- README.md

## How to Run

1. Install Python 3.
2. Download or clone this repository.
3. Open the project folder in VS Code.
4. Run the following command:

```bash
python main.py
```

5. The DemandWise desktop application will open.

## Demand Estimation

The project uses the Simple Moving Average formula:

Moving Average = Sum of Recent Sales / Number of Weeks

## Reorder Calculation

Reorder Quantity = Estimated Demand + Safety Stock - Current Stock

## Project Type

College Python Programming Project

## Author

Student Project – DemandWise

