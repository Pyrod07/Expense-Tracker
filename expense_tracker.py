import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import mysql.connector
import csv
from tkcalendar import DateEntry
from datetime import datetime
import os 


db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="computer",
    database="expense_tracker"
)
cursor = db.cursor()


filter_active = False
is_fullscreen = False


LIGHT = {"bg": "#f4f6f8", "card": "#ffffff", "text": "#000000"}
DARK  = {"bg": "#1e1e1e", "card": "#2b2b2b", "text": "#ffffff"}
theme = LIGHT


root = tk.Tk()
root.title("Expense Tracker")
root.geometry("1100x800")

FONT = ("Segoe UI", 10)
TITLE_FONT = ("Segoe UI", 18, "bold")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def load_image(filename):
    path = os.path.join(BASE_DIR, "images", filename)
    if not os.path.exists(path):
        print(f"⚠ Image not found: {path}")
    return tk.PhotoImage(file=path)


logo_img   = load_image("logo.png")
add_img    = load_image("add.png")
delete_img = load_image("delete.png")
export_img = load_image("export.png")


canvas = tk.Canvas(root, highlightthickness=0)
v_scroll = ttk.Scrollbar(root, orient="vertical", command=canvas.yview)
canvas.configure(yscrollcommand=v_scroll.set)

v_scroll.pack(side="right", fill="y")
canvas.pack(side="left", fill="both", expand=True)

main_frame = tk.Frame(canvas)
canvas_window = canvas.create_window((0, 0), window=main_frame, anchor="nw")

def on_canvas_configure(event):
    canvas.configure(scrollregion=canvas.bbox("all"))
    canvas.itemconfig(canvas_window, width=canvas.winfo_width())

canvas.bind("<Configure>", on_canvas_configure)

def on_mousewheel(event):
    canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

canvas.bind_all("<MouseWheel>", on_mousewheel)


def toggle_fullscreen():
    global is_fullscreen
    is_fullscreen = not is_fullscreen
    root.attributes("-fullscreen", is_fullscreen)

def exit_fullscreen(event=None):
    global is_fullscreen
    is_fullscreen = False
    root.attributes("-fullscreen", False)

root.bind("<Escape>", exit_fullscreen)


def apply_theme():
    main_frame.configure(bg=theme["bg"])
    header.configure(bg=theme["bg"])
    title_lbl.configure(bg=theme["bg"], fg=theme["text"])
    summary_lbl.configure(bg=theme["bg"], fg=theme["text"])
    for f in [form, filter_frame, table_frame, budget_frame]:
        f.configure(bg=theme["card"])
    for l in labels:
        l.configure(bg=theme["card"], fg=theme["text"])

def toggle_theme():
    global theme
    theme = DARK if theme == LIGHT else LIGHT
    apply_theme()


header = tk.Frame(main_frame)
header.pack(pady=10)

tk.Label(header, image=logo_img).pack()
title_lbl = tk.Label(header, text="Expense Tracker", font=TITLE_FONT)
title_lbl.pack()

tk.Button(header, text="🌙 Toggle Dark Mode", command=toggle_theme).pack(pady=2)
tk.Button(header, text="⛶ Full Screen", command=toggle_fullscreen).pack(pady=2)


budget_frame = tk.Frame(main_frame, padx=10, pady=10)
budget_frame.pack(fill="x", padx=20)

tk.Label(budget_frame, text="Monthly Budget ₹", font=FONT).grid(row=0, column=0)
monthly_budget = tk.Entry(budget_frame, width=10)
monthly_budget.grid(row=0, column=1, padx=5)

tk.Label(budget_frame, text="Month (YYYY-MM)", font=FONT).grid(row=0, column=2)
budget_month = tk.Entry(budget_frame, width=10)
budget_month.insert(0, datetime.now().strftime("%Y-%m"))
budget_month.grid(row=0, column=3, padx=5)

def save_monthly_budget():
    cursor.execute(
        "INSERT INTO monthly_budget(month,budget) VALUES(%s,%s) "
        "ON DUPLICATE KEY UPDATE budget=%s",
        (budget_month.get(), float(monthly_budget.get()), float(monthly_budget.get()))
    )
    db.commit()
    calculate_expenses()

tk.Button(budget_frame, text="Save Budget",
          command=save_monthly_budget).grid(row=0, column=4, padx=10)


form = tk.Frame(main_frame, padx=15, pady=15)
form.pack(fill="x", padx=20, pady=10)

labels = []
def lbl(text, r, c):
    l = tk.Label(form, text=text, font=FONT)
    l.grid(row=r, column=c, sticky="w", pady=6)
    labels.append(l)

lbl("Category",0,0)
category_box = ttk.Combobox(
    form, values=["Food","Travel","Rent","Shopping","Bills","Others"], state="readonly"
)
category_box.grid(row=0,column=1)
category_box.current(0)

lbl("Amount",0,2)
amount_entry = tk.Entry(form)
amount_entry.grid(row=0,column=3)

lbl("Payment Mode",1,0)
payment_box = ttk.Combobox(
    form, values=["Cash","UPI","Card"], state="readonly"
)
payment_box.grid(row=1,column=1)
payment_box.current(0)

lbl("Description",2,0)
desc_text = tk.Text(form, height=3)
desc_text.grid(row=2,column=1,columnspan=3,sticky="we")

lbl("Date",3,0)
date_entry = DateEntry(form, date_pattern="yyyy-mm-dd")
date_entry.grid(row=3,column=1)


btns = tk.Frame(main_frame)
btns.pack(pady=10)

tk.Button(btns,image=add_img,text=" Add",compound="left",
          bg="#4CAF50",fg="white",command=lambda:add_expense()).grid(row=0,column=0,padx=5)

tk.Button(btns,image=delete_img,text=" Delete",compound="left",
          bg="#f44336",fg="white",command=lambda:delete_expense()).grid(row=0,column=1,padx=5)

tk.Button(btns,image=export_img,text=" Export CSV",compound="left",
          bg="#607d8b",fg="white",command=lambda:export_csv()).grid(row=0,column=2,padx=5)

tk.Button(btns,text=" Calculate",
          bg="#9C27B0",fg="white",command=lambda:calculate_expenses()).grid(row=0,column=3,padx=5)


filter_frame = tk.Frame(main_frame, padx=10, pady=10)
filter_frame.pack(fill="x", padx=20)

tk.Label(filter_frame,text="From").grid(row=0,column=0)
from_date = DateEntry(filter_frame, date_pattern="yyyy-mm-dd")
from_date.grid(row=0,column=1)

tk.Label(filter_frame,text="To").grid(row=0,column=2)
to_date = DateEntry(filter_frame, date_pattern="yyyy-mm-dd")
to_date.grid(row=0,column=3)

tk.Button(filter_frame,text="Apply Filter",command=lambda:apply_filter()).grid(row=0,column=4,padx=5)
tk.Button(filter_frame,text="Clear Filter",command=lambda:clear_filter()).grid(row=0,column=5,padx=5)


table_frame = tk.Frame(main_frame, padx=10, pady=10)
table_frame.pack(fill="both", expand=True)

tree = ttk.Treeview(
    table_frame,
    columns=("S.No","ID","Amount","Category","Payment Mode","Description","Date"),
    show="headings"
)

tree.pack(fill="both", expand=True)


summary_lbl = tk.Label(main_frame, font=("Segoe UI",12,"bold"))
summary_lbl.pack(pady=6)


def apply_filter():
    global filter_active
    filter_active = True
    calculate_expenses()

def clear_filter():
    global filter_active
    filter_active = False
    calculate_expenses()

def add_expense():
    cursor.execute(
        "INSERT INTO expenses(amount,category,description,payment_mode,date) "
        "VALUES(%s,%s,%s,%s,%s)",
        (
            float(amount_entry.get()),
            category_box.get(),
            desc_text.get("1.0","end").strip(),
            payment_box.get(),
            date_entry.get_date().strftime("%Y-%m-%d")
        )
    )
    db.commit()
    calculate_expenses()

def delete_expense():
    selected = tree.selection()
    for item in selected:
        expense_id = tree.item(item,"values")[1]
        cursor.execute("DELETE FROM expenses WHERE id=%s",(expense_id,))
    db.commit()
    calculate_expenses()

def export_csv():
    file = filedialog.asksaveasfilename(defaultextension=".csv")
    if not file:
        return
    cursor.execute("SELECT * FROM expenses")
    with open(file,"w",newline="") as f:
        csv.writer(f).writerows(cursor.fetchall())

def calculate_expenses():
    tree.delete(*tree.get_children())
    total = 0
    cursor.execute("SELECT id,amount,category,description,payment_mode,date FROM expenses")
    for i,r in enumerate(cursor.fetchall(),start=1):
        tree.insert("",tk.END,values=(i,r[0],r[1],r[2],r[4],r[3],r[5]))
        total += float(r[1])
    summary_lbl.config(text=f"Total Expenses: ₹{total:.2f}")


apply_theme()
calculate_expenses()
root.mainloop()
db.close()