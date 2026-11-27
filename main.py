import csv
import os
import tkinter as tk
from tkinter import ttk, messagebox
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRODUCTS_FILE = os.path.join(BASE_DIR, "products.csv")
SALES_FILE = os.path.join(BASE_DIR, "sales_data.csv")
DEFAULT_WINDOW = 5
def load_products(filename=PRODUCTS_FILE):
    """Load product details from products.csv into a dictionary."""
    products = {}
    try:
        with open(filename, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                product_id = row["product_id"].strip().upper()
                products[product_id] = {
                    "name": row["product_name"].strip(),
                    "current_stock": int(row["current_stock"]),
                    "safety_stock": int(row["safety_stock"]),
                }
    except FileNotFoundError:
        print(f"Error: '{filename}' file was not found.")
    except (ValueError, KeyError) as error:
        print(f"Error reading product data: {error}")
    except Exception as error:
        print(f"Unexpected error loading products: {error}")
    return products


def load_sales_data(filename=SALES_FILE):
    """Load weekly sales records from sales_data.csv grouped by product ID."""
    sales_data = {}
    try:
        with open(filename, mode="r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                product_id = row["product_id"].strip().upper()
                record = {
                    "week": row["week"].strip(),
                    "units_sold": int(row["units_sold"]),
                }
                if product_id not in sales_data:
                    sales_data[product_id] = []
                sales_data[product_id].append(record)
    except FileNotFoundError:
        print(f"Error: '{filename}' file was not found.")
    except (ValueError, KeyError) as error:
        print(f"Error reading sales data: {error}")
    except Exception as error:
        print(f"Unexpected error loading sales data: {error}")
    return sales_data


def format_number(value):
    """Display whole numbers cleanly without '.0', otherwise round to 2 decimals."""
    if float(value).is_integer():
        return str(int(value))
    return f"{value:.2f}"


def select_product(products):
    """Prompt the user to choose a valid product ID."""
    if not products:
        print("No products available.")
        return None

    print("\nAvailable Products:")
    for pid, info in products.items():
        print(f"  {pid} - {info['name']}")

    while True:
        product_id = input("\nEnter Product ID (e.g., P101): ").strip().upper()
        if not product_id:
            print("Input cannot be empty. Please enter a Product ID.")
            continue
        if product_id not in products:
            print(f"Product ID '{product_id}' not found. Please try again.")
            continue
        return product_id


def show_products(products):
    """Display all products with their ID, name, and current stock."""
    if not products:
        print("\nNo product records to display.")
        return

    print("\n" + "-" * 58)
    print(f"{'ID':<8} {'Product Name':<22} {'Current Stock':<15} {'Safety Stock'}")
    print("-" * 58)
    for pid, info in products.items():
        print(
            f"{pid:<8} {info['name']:<22} {info['current_stock']:<15} {info['safety_stock']}"
        )
    print("-" * 58)


def show_sales_history(products, sales_data):
    """Display historical weekly sales for a selected product."""
    product_id = select_product(products)
    if not product_id:
        return

    records = sales_data.get(product_id, [])
    product_name = products[product_id]["name"]

    print(f"\nSales History for {product_name} ({product_id})")
    if not records:
        print("No sales records found for this product.")
        return

    print("-" * 30)
    print(f"{'Period':<15} {'Units Sold'}")
    print("-" * 30)
    total_units = 0
    for record in records:
        print(f"{record['week']:<15} {record['units_sold']}")
        total_units += record["units_sold"]
    print("-" * 30)
    print(f"Total Weeks: {len(records)} | Total Sold: {total_units} units")


def calculate_moving_average(sales_values, window=DEFAULT_WINDOW):
    """Calculate simple moving average over the most recent 'window' values."""
    if not sales_values or window <= 0:
        return 0.0

    # If fewer sales records exist than the window size, use all available records
    actual_window = min(window, len(sales_values))
    recent_sales = sales_values[-actual_window:]
    return round(sum(recent_sales) / len(recent_sales), 2)


def get_window_input():
    """Ask the user for moving average window size with validation."""
    while True:
        raw = input(
            f"Enter moving average window size (press Enter for {DEFAULT_WINDOW}): "
        ).strip()
        if raw == "":
            return DEFAULT_WINDOW
        try:
            window = int(raw)
            if window <= 0:
                print("Window size must be greater than zero.")
                continue
            return window
        except ValueError:
            print("Invalid input. Please enter a valid number.")


def estimate_demand(products, sales_data):
    """Estimate future demand for a chosen product using a moving average."""
    product_id = select_product(products)
    if not product_id:
        return

    records = sales_data.get(product_id, [])
    if not records:
        print("Not enough sales data to estimate demand.")
        return

    window = get_window_input()
    sales_values = [record["units_sold"] for record in records]
    used_count = min(window, len(sales_values))
    recent_values = sales_values[-used_count:]

    estimated = calculate_moving_average(sales_values, window)
    product_name = products[product_id]["name"]

    print(f"\n--- Demand Estimate: {product_name} ({product_id}) ---")
    if used_count < window:
        print(f"Note: Only {used_count} weeks of data available (using all {used_count}).")
    print(f"Recent {used_count} sales values : {', '.join(str(v) for v in recent_values)}")
    print(f"Calculation          : ({' + '.join(str(v) for v in recent_values)}) / {used_count}")
    print(f"Estimated Demand     : {format_number(estimated)} units")


def compare_prediction(products, sales_data):
    """Compare moving-average prediction against the latest actual sales value."""
    product_id = select_product(products)
    if not product_id:
        return

    records = sales_data.get(product_id, [])
    if len(records) < 2:
        print("At least 2 weeks of sales data are required to compare predicted vs actual.")
        return

    # Use prior weeks to predict the latest week, then compare with actual sales
    prior_values = [record["units_sold"] for record in records[:-1]]
    actual_record = records[-1]
    actual_demand = actual_record["units_sold"]

    used_count = min(DEFAULT_WINDOW, len(prior_values))
    predicted_demand = calculate_moving_average(prior_values, DEFAULT_WINDOW)
    difference = round(abs(actual_demand - predicted_demand), 2)

    product_name = products[product_id]["name"]
    print(f"\n--- Predicted vs Actual: {product_name} ({product_id}) ---")
    print(f"Target Period    : {actual_record['week']}")
    print(f"Based on prior {used_count} weeks: {prior_values[-used_count:]}")
    print(f"Predicted Demand : {format_number(predicted_demand)} units")
    print(f"Actual Demand    : {actual_demand} units")
    print(f"Difference       : {format_number(difference)} units")

    if actual_demand == 0:
        print("Prediction Error : N/A (actual demand is 0)")
    else:
        error_percent = round((difference / actual_demand) * 100, 2)
        print(f"Prediction Error : {format_number(error_percent)}%")


def compute_reorder(estimated_demand, current_stock, safety_stock):
    """
    Calculate reorder quantity using:
    Reorder Quantity = Estimated Demand + Safety Stock - Current Stock
    """
    return round(estimated_demand) + safety_stock - current_stock


def calculate_reorder_quantity(products, sales_data):
    """Calculate and display recommended reorder quantity for a selected product."""
    product_id = select_product(products)
    if not product_id:
        return

    records = sales_data.get(product_id, [])
    if not records:
        print("No sales data available to estimate demand for this product.")
        return

    info = products[product_id]
    sales_values = [record["units_sold"] for record in records]
    estimated_demand = calculate_moving_average(sales_values, DEFAULT_WINDOW)
    rounded_demand = round(estimated_demand)

    current_stock = info["current_stock"]
    safety_stock = info["safety_stock"]
    reorder_qty = compute_reorder(estimated_demand, current_stock, safety_stock)

    print(f"\n--- Reorder Calculation: {info['name']} ({product_id}) ---")
    print(f"Estimated Demand : {format_number(estimated_demand)} units (rounded: {rounded_demand})")
    print(f"Safety Stock     : {safety_stock} units")
    print(f"Current Stock    : {current_stock} units")
    print(f"Formula          : {rounded_demand} + {safety_stock} - {current_stock} = {reorder_qty}")

    if reorder_qty <= 0:
        print("Recommendation   : No reorder required.")
    else:
        print(f"Recommended Reorder Quantity : {reorder_qty} units")


def generate_report(products, sales_data):
    """Generate a summary report for a selected product."""
    product_id = select_product(products)
    if not product_id:
        return

    info = products[product_id]
    records = sales_data.get(product_id, [])
    if not records:
        print("No sales data available to generate a full report.")
        return

    sales_values = [record["units_sold"] for record in records]
    overall_average = round(sum(sales_values) / len(sales_values), 2)
    estimated_demand = calculate_moving_average(sales_values, DEFAULT_WINDOW)
    reorder_qty = compute_reorder(
        estimated_demand, info["current_stock"], info["safety_stock"]
    )

    print("\n" + "=" * 46)
    print("           DEMANDWISE PRODUCT REPORT")
    print("=" * 46)
    print(f"Product Name                 : {info['name']} ({product_id})")
    print(f"Historical Sales             : {', '.join(str(v) for v in sales_values)}")
    print(f"Average Demand (All Weeks)   : {format_number(overall_average)} units")
    print(f"Estimated Demand (Last {min(DEFAULT_WINDOW, len(sales_values))} Wk) : {format_number(estimated_demand)} units")
    print(f"Current Stock                : {info['current_stock']} units")
    print(f"Safety Stock                 : {info['safety_stock']} units")

    if reorder_qty <= 0:
        print("Recommended Reorder Quantity : No reorder required.")
    else:
        print(f"Recommended Reorder Quantity : {reorder_qty} units")
    print("=" * 46)


def add_sales_data(products, sales_data, filename=SALES_FILE):
    """Validate and append a new weekly sales record to sales_data.csv."""
    product_id = select_product(products)
    if not product_id:
        return

    next_week_num = len(sales_data.get(product_id, [])) + 1
    while True:
        week_label = input(
            f"Enter Week/Period (e.g., Week {next_week_num}): "
        ).strip()
        if not week_label:
            print("Week/Period cannot be empty.")
            continue
        break

    while True:
        qty_input = input("Enter Units Sold: ").strip()
        if not qty_input:
            print("Sales quantity cannot be empty.")
            continue
        try:
            units_sold = int(qty_input)
            if units_sold < 0:
                print("Sales quantity cannot be negative. Please enter 0 or more.")
                continue
            break
        except ValueError:
            print("Invalid input. Please enter a valid number.")

    try:
        file_exists = os.path.exists(filename)
        with open(filename, mode="a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            if not file_exists:
                writer.writerow(["product_id", "week", "units_sold"])
            writer.writerow([product_id, week_label, units_sold])

        if product_id not in sales_data:
            sales_data[product_id] = []
        sales_data[product_id].append({"week": week_label, "units_sold": units_sold})

        print(
            f"\nSuccess: Added {units_sold} units for {products[product_id]['name']} ({week_label})."
        )
    except Exception as error:
        print(f"Error saving sales data: {error}")


def display_menu():
    """Print the main application menu."""
    print("\n========================================")
    print("             DEMANDWISE")
    print("       Product Demand Estimator")
    print("========================================")
    print("\n1. View Products")
    print("2. View Sales History")
    print("3. Estimate Demand")
    print("4. Compare Predicted vs Actual")
    print("5. Calculate Reorder Quantity")
    print("6. Generate Product Report")
    print("7. Add Sales Data")
    print("8. Exit")


def main():
    """Main loop for the DemandWise terminal application."""
    products = load_products()
    sales_data = load_sales_data()

    if not products:
        print("Warning: Product catalog could not be loaded. Check products.csv.")

    while True:
        display_menu()
        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            show_products(products)
        elif choice == "2":
            show_sales_history(products, sales_data)
        elif choice == "3":
            estimate_demand(products, sales_data)
        elif choice == "4":
            compare_prediction(products, sales_data)
        elif choice == "5":
            calculate_reorder_quantity(products, sales_data)
        elif choice == "6":
            generate_report(products, sales_data)
        elif choice == "7":
            add_sales_data(products, sales_data)
        elif choice == "8":
            print("\nThank you for using DemandWise. Goodbye!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 8.")


def start_gui():
    root = tk.Tk()
    root.title("DemandWise - Product Demand Estimator")
    root.geometry("850x600")
    root.configure(bg="#F3F6FB")

    # Main heading
    heading = tk.Label(
        root,
        text="DEMANDWISE",
        font=("Arial", 24, "bold"),
        bg="#F3F6FB",
        fg="#1E3A5F"
    )
    heading.pack(pady=(25, 5))

    subtitle = tk.Label(
        root,
        text="Product Demand Estimation System",
        font=("Arial", 11),
        bg="#F3F6FB",
        fg="#64748B"
    )
    subtitle.pack(pady=5)

    # Load products
    products = load_products()
    sales_data = load_sales_data()

    # Product selection
    tk.Label(
        root,
        text="Select Product",
        font=("Arial", 12, "bold"),
        bg="#F3F6FB"
    ).pack(pady=(25, 5))

    product_var = tk.StringVar()

    product_dropdown = ttk.Combobox(
        root,
        textvariable=product_var,
        state="readonly",
        width=35,
        values=[
            f"{pid} - {info['name']}"
            for pid, info in products.items()
        ]
    )
    product_dropdown.pack(pady=5)

    if products:
        product_dropdown.current(0)

    # Result display
    result = tk.Text(
        root,
        height=12,
        width=75,
        font=("Consolas", 10),
        bg="white",
        fg="#1E293B"
    )
    result.pack(pady=20)

    def get_selected_product():
        selected = product_var.get()
        if not selected:
            messagebox.showwarning("Warning", "Please select a product.")
            return None
        return selected.split(" - ")[0]

    def show_demand():
        pid = get_selected_product()
        if not pid:
            return

        records = sales_data.get(pid, [])
        if not records:
            messagebox.showwarning("No Data", "No sales history available.")
            return

        values = [r["units_sold"] for r in records]
        demand = calculate_moving_average(values)

        result.delete("1.0", tk.END)
        result.insert(tk.END, f"Product: {products[pid]['name']}\n")
        result.insert(tk.END, f"Historical Sales: {values}\n")
        result.insert(tk.END, f"Estimated Demand: {format_number(demand)} units\n")

    def show_reorder():
        pid = get_selected_product()
        if not pid:
            return

        records = sales_data.get(pid, [])
        if not records:
            messagebox.showwarning("No Data", "No sales history available.")
            return

        info = products[pid]
        values = [r["units_sold"] for r in records]
        demand = calculate_moving_average(values)

        quantity = compute_reorder(
            demand,
            info["current_stock"],
            info["safety_stock"]
        )

        result.delete("1.0", tk.END)
        result.insert(tk.END, f"Product: {info['name']}\n")
        result.insert(tk.END, f"Estimated Demand: {demand} units\n")
        result.insert(tk.END, f"Current Stock: {info['current_stock']} units\n")
        result.insert(tk.END, f"Safety Stock: {info['safety_stock']} units\n")

        if quantity > 0:
            result.insert(tk.END, f"\nRecommended Reorder: {quantity} units")
        else:
            result.insert(tk.END, "\nNo reorder required.")

    def show_history():
        pid = get_selected_product()
        if not pid:
            return

        records = sales_data.get(pid, [])
        result.delete("1.0", tk.END)
        result.insert(tk.END, f"Sales History: {products[pid]['name']}\n\n")

        if not records:
            result.insert(tk.END, "No sales records available.")
            return

        for record in records:
            result.insert(
                tk.END,
                f"{record['week']}: {record['units_sold']} units\n"
            )

    # Buttons
    button_frame = tk.Frame(root, bg="#F3F6FB")
    button_frame.pack(pady=5)

    ttk.Button(
        button_frame,
        text="Estimate Demand",
        command=show_demand
    ).grid(row=0, column=0, padx=10, pady=5)

    ttk.Button(
        button_frame,
        text="Sales History",
        command=show_history
    ).grid(row=0, column=1, padx=10, pady=5)

    ttk.Button(
        button_frame,
        text="Reorder Recommendation",
        command=show_reorder
    ).grid(row=0, column=2, padx=10, pady=5)

    ttk.Button(
        root,
        text="Exit Application",
        command=root.destroy
    ).pack(pady=15)

    root.mainloop()

if __name__ == "__main__":
    start_gui()