# ============================================================
# PennyPilot - track where your money goes
# Tkinter builds the window, Matplotlib draws the charts.
# ============================================================

import csv                          # read and write the spending file
import os                           # check whether the file exists yet
from datetime import date           # get today's date for each expense
from tkinter import *               # Tk, Label, Button, Entry, Listbox, Frame...
from tkinter import ttk, messagebox # ttk has Combobox; messagebox gives pop-ups
import matplotlib.pyplot as plt     # draws the charts

# The file where all spending is saved, so it stays after you close the app
DATA_FILE = "spending.csv"

# Choices for the category drop-down. Change these to whatever fits you.
CATEGORIES = ["Food", "Fun", "Clothes", "Transport", "School", "Savings", "Other"]

# Every expense is saved here as a dictionary, for example:
# {"date": "2026-12-04", "item": "Pizza", "category": "Food", "amount": 6.50}
expenses = []


# ---------- saving and loading ----------

def load_expenses():
    """Read saved spending from the CSV file into the expenses list."""
    if os.path.exists(DATA_FILE):  # the file won't exist the very first time
        with open(DATA_FILE, newline="") as f:
            for row in csv.DictReader(f):           # each row comes in as a dictionary
                row["amount"] = float(row["amount"])  # CSV stores text, so turn it back into a number
                expenses.append(row)


def save_expenses():
    """Write the whole expenses list to the CSV file (replaces the old file)."""
    with open(DATA_FILE, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["date", "item", "category", "amount"])
        writer.writeheader()        # first line: the column names
        writer.writerows(expenses)  # one line for each expense


# ---------- button actions ----------

def add_expense():
    """Runs when you click Add (or press Enter)."""
    item = item_entry.get().strip()  # what you bought, without extra spaces
    category = category_box.get()    # the category picked in the drop-down

    # float() fails if the amount isn't a number, so catch that mistake
    try:
        amount = float(amount_entry.get())
    except ValueError:
        messagebox.showerror("Oops", "Amount must be a number, like 4.50")
        return  # stop here and don't add anything

    # Don't allow a blank item name or a zero/negative amount
    if item == "" or amount <= 0:
        messagebox.showwarning("Oops", "Type what you bought and a positive amount.")
        return

    # Everything is OK, so add the expense, save it, and clear the boxes
    expenses.append({"date": str(date.today()), "item": item,
                     "category": category, "amount": amount})
    save_expenses()
    item_entry.delete(0, END)
    amount_entry.delete(0, END)
    refresh_list()  # redraw the list so the new expense shows up


def delete_selected():
    """Delete the expense you clicked on in the list."""
    selected = listbox.curselection()  # a tuple of selected row numbers, e.g. (2,)
    if not selected:                   # nothing clicked, so do nothing
        return
    if messagebox.askyesno("Delete", "Delete this expense?"):  # ask before deleting
        expenses.pop(selected[0])  # list row number = position in the expenses list
        save_expenses()
        refresh_list()


def refresh_list():
    """Clear the list box, refill it from expenses, and update the total."""
    listbox.delete(0, END)  # remove every old row
    for e in expenses:
        # :<18 pads the text to 18 characters so the columns line up
        # :.2f shows the money with exactly 2 decimal places
        listbox.insert(END, f"{e['date']}  {e['item']:<18} {e['category']:<10} ${e['amount']:.2f}")

    total = sum(e["amount"] for e in expenses)  # add up every amount
    total_label.config(text=f"Total spent: ${total:.2f}")


def totals_by_category():
    """Add up spending per category, e.g. {"Food": 23.5, "Fun": 10.0}."""
    totals = {}
    for e in expenses:
        # .get(..., 0) starts at 0 the first time a category shows up
        totals[e["category"]] = totals.get(e["category"], 0) + e["amount"]
    return totals


def show_pie_chart():
    """Open a pie chart showing what percent went to each category."""
    totals = totals_by_category()
    if not totals:  # can't draw a chart with no data
        messagebox.showinfo("No data", "Add some spending first!")
        return
    # autopct writes the percentage on each slice
    # startangle=90 starts the first slice at the top
    plt.pie(totals.values(), labels=totals.keys(), autopct="%1.1f%%", startangle=90)
    plt.title("Where my money went")
    plt.show()  # opens the chart in its own window


def show_bar_chart():
    """Open a bar chart showing dollars spent per category."""
    totals = totals_by_category()
    if not totals:
        messagebox.showinfo("No data", "Add some spending first!")
        return
    plt.bar(totals.keys(), totals.values(), color="#4C9F70")  # one green bar per category
    plt.title("Spending by category")
    plt.ylabel("Dollars ($)")
    plt.show()


# ---------- building the window ----------

window = Tk()                    # create the main window
window.title("PennyPilot")       # text in the title bar
window.geometry("560x480")       # width x height in pixels

# Big title at the top
Label(window, text="PennyPilot", font=("Arial", 22, "bold")).pack(pady=8)

# A Frame holds the input row so grid() can line things up side by side
form = Frame(window)
form.pack(pady=5)

# Row of inputs: What: [____]  $ [___]  [Category v]  [Add]
Label(form, text="What:").grid(row=0, column=0, padx=4)
item_entry = Entry(form, width=16)            # type what you bought
item_entry.grid(row=0, column=1, padx=4)

Label(form, text="$").grid(row=0, column=2)
amount_entry = Entry(form, width=8)           # type how much it cost
amount_entry.grid(row=0, column=3, padx=4)

# readonly means you must pick from the list and can't type a new category
category_box = ttk.Combobox(form, values=CATEGORIES, width=10, state="readonly")
category_box.current(0)                       # start with the first category selected
category_box.grid(row=0, column=4, padx=4)

# command= is the function that runs when the button is clicked (no () after it!)
Button(form, text="Add", command=add_expense).grid(row=0, column=5, padx=4)

# The list of all expenses. Courier keeps every letter the same width so columns line up.
listbox = Listbox(window, width=70, height=12, font=("Courier", 10))
listbox.pack(pady=8)

# Shows the running total. refresh_list() updates its text.
total_label = Label(window, text="Total spent: $0.00", font=("Arial", 14))
total_label.pack()

# Bottom row of buttons
buttons = Frame(window)
buttons.pack(pady=10)
Button(buttons, text="Delete selected", command=delete_selected).grid(row=0, column=0, padx=5)
Button(buttons, text="Pie chart", command=show_pie_chart).grid(row=0, column=1, padx=5)
Button(buttons, text="Bar chart", command=show_bar_chart).grid(row=0, column=2, padx=5)

# Keyboard shortcut: pressing Enter does the same thing as clicking Add.
# lambda is needed because bind() passes an "event" that add_expense() doesn't use.
window.bind("<Return>", lambda event: add_expense())

# Start-up: load saved spending, show it, then keep the window open
load_expenses()
refresh_list()
window.mainloop()  # keeps the app running until you close the window
