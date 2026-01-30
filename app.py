import customtkinter as ctk
from tkinter import messagebox, ttk
import sqlite3
from datetime import datetime
import os

DATABASE = 'inventory_tk.db'

# Set global theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

def init_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    price REAL NOT NULL,
                    quantity INTEGER NOT NULL
                )''')
    c.execute('''CREATE TABLE IF NOT EXISTS sales (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    product_id INTEGER,
                    quantity INTEGER,
                    sale_date TEXT,
                    total_price REAL,
                    customer_name TEXT,
                    customer_phone TEXT,
                    FOREIGN KEY(product_id) REFERENCES products(id)
                )''')
    conn.commit()
    conn.close()

class InventoryApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("🚀 Inventory & Sales Tracker Pro")
        self.geometry("1100x750")
        self.resizable(True, True)
        
        # Configure dark Treeview style
        self.configure_treeview_style()
        
        self.create_widgets()
        self.populate_products()
        init_db()

    def configure_treeview_style(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview", 
                       background="#2B2B2B", 
                       foreground="#FFFFFF", 
                       fieldbackground="#2B2B2B",
                       rowheight=25,
                       font=('Segoe UI', 11))
        style.map("Treeview", 
                 background=[('selected', '#1F538D')],
                 foreground=[('selected', 'white')])
        style.configure("Treeview.Heading",
                       background="#1F1F1F",
                       foreground="#FFFFFF",
                       font=('Segoe UI', 12, 'bold'))

    def create_widgets(self):
        # Main header
        header_frame = ctk.CTkFrame(self, height=80, corner_radius=0)
        header_frame.pack(fill="x", padx=10, pady=(10, 0))
        header_frame.pack_propagate(False)
        
        title = ctk.CTkLabel(header_frame, text="📦 INVENTORY & SALES MANAGEMENT SYSTEM", 
                           font=ctk.CTkFont(size=28, weight="bold"))
        title.pack(expand=True)

        # Tab control
        self.tabControl = ctk.CTkTabview(self, height=650, corner_radius=15)
        self.tabControl.pack(fill="both", expand=True, padx=15, pady=10)

        # Create tabs
        self.tab_inventory = self.tabControl.add("📋 Inventory")
        self.tab_add_product = self.tabControl.add("➕ Add Product")
        self.tab_sales = self.tabControl.add("💰 Record Sale")
        self.tab_bill = self.tabControl.add("🧾 Generate Bill")
        self.tab_report = self.tabControl.add("📊 Reports")

        # Build all tabs
        self.build_inventory_tab()
        self.build_add_product_tab()
        self.build_sales_tab()
        self.build_bill_tab()
        self.build_report_tab()

    def build_inventory_tab(self):
        # Search frame
        search_frame = ctk.CTkFrame(self.tab_inventory, height=60, corner_radius=10)
        search_frame.pack(fill="x", padx=20, pady=(20, 10))
        search_frame.pack_propagate(False)
        
        ctk.CTkLabel(search_frame, text="🔍 Search:", font=ctk.CTkFont(size=14)).pack(side="left", padx=20, pady=18)
        self.search_var = ctk.StringVar()
        self.search_entry = ctk.CTkEntry(search_frame, textvariable=self.search_var, width=300, placeholder_text="Search products...")
        self.search_entry.pack(side="left", padx=(0, 20), pady=18)
        self.search_entry.bind('<KeyRelease>', self.on_search)

        # Treeview with scrollbar
        tree_frame = ctk.CTkFrame(self.tab_inventory)
        tree_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        self.tree_inv = ttk.Treeview(tree_frame, columns=('ID','Name','Price','Quantity','Low Stock'), show='headings')
        self.tree_inv.heading('ID', text='ID')
        self.tree_inv.heading('Name', text='Product Name')
        self.tree_inv.heading('Price', text='Price (₹)')
        self.tree_inv.heading('Quantity', text='Stock')
        self.tree_inv.heading('Low Stock', text='⚠️')
        
        self.tree_inv.column('ID', width=50)
        self.tree_inv.column('Name', width=300)
        self.tree_inv.column('Price', width=120)
        self.tree_inv.column('Quantity', width=100)
        self.tree_inv.column('Low Stock', width=80)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree_inv.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree_inv.xview)
        self.tree_inv.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        self.tree_inv.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")

        # Buttons
        btn_frame = ctk.CTkFrame(self.tab_inventory)
        btn_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkButton(btn_frame, text="🔄 Refresh", command=self.populate_products, width=120).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="📤 Export CSV", command=self.export_inventory, width=120).pack(side="left", padx=10)

    def build_add_product_tab(self):
        frame = ctk.CTkFrame(self.tab_add_product, corner_radius=15)
        frame.pack(fill="both", expand=True, padx=30, pady=30)

        # Title
        title = ctk.CTkLabel(frame, text="➕ Add New Product", font=ctk.CTkFont(size=24, weight="bold"))
        title.pack(pady=30)

        input_frame = ctk.CTkFrame(frame)
        input_frame.pack(pady=20)

        # Product inputs
        ctk.CTkLabel(input_frame, text="Product Name:", font=ctk.CTkFont(size=16)).grid(row=0, column=0, sticky="w", padx=30, pady=15)
        self.entry_name = ctk.CTkEntry(input_frame, width=350, height=40, font=ctk.CTkFont(size=14), placeholder_text="Enter product name")
        self.entry_name.grid(row=0, column=1, padx=20, pady=15, sticky="ew")

        ctk.CTkLabel(input_frame, text="Price (₹):", font=ctk.CTkFont(size=16)).grid(row=1, column=0, sticky="w", padx=30, pady=15)
        self.entry_price = ctk.CTkEntry(input_frame, width=350, height=40, font=ctk.CTkFont(size=14), placeholder_text="0.00")
        self.entry_price.grid(row=1, column=1, padx=20, pady=15, sticky="ew")

        ctk.CTkLabel(input_frame, text="Initial Quantity:", font=ctk.CTkFont(size=16)).grid(row=2, column=0, sticky="w", padx=30, pady=15)
        self.entry_quantity = ctk.CTkEntry(input_frame, width=350, height=40, font=ctk.CTkFont(size=14), placeholder_text="0")
        self.entry_quantity.grid(row=2, column=1, padx=20, pady=15, sticky="ew")

        input_frame.grid_columnconfigure(1, weight=1)

        # Buttons
        btn_frame = ctk.CTkFrame(frame)
        btn_frame.pack(pady=30)
        
        ctk.CTkButton(btn_frame, text="✅ Add Product", command=self.add_product, width=200, height=45, font=ctk.CTkFont(size=16)).pack(side="left", padx=20)
        ctk.CTkButton(btn_frame, text="🧹 Clear", command=self.clear_add_form, width=150, height=45, fg_color="transparent", border_width=2).pack(side="left", padx=20)

    def build_sales_tab(self):
        frame = ctk.CTkFrame(self.tab_sales, corner_radius=15)
        frame.pack(fill="both", expand=True, padx=30, pady=30)

        title = ctk.CTkLabel(frame, text="💰 Record Sale", font=ctk.CTkFont(size=24, weight="bold"))
        title.pack(pady=30)

        input_frame = ctk.CTkFrame(frame)
        input_frame.pack(pady=20, padx=40, fill="x")

        ctk.CTkLabel(input_frame, text="Select Product:", font=ctk.CTkFont(size=16)).grid(row=0, column=0, sticky="w", padx=30, pady=15)
        self.combo_sales_product = ctk.CTkComboBox(input_frame, width=350, height=40, font=ctk.CTkFont(size=14), state="readonly")
        self.combo_sales_product.grid(row=0, column=1, padx=20, pady=15, sticky="ew")

        ctk.CTkLabel(input_frame, text="Quantity Sold:", font=ctk.CTkFont(size=16)).grid(row=1, column=0, sticky="w", padx=30, pady=15)
        self.entry_sales_qty = ctk.CTkEntry(input_frame, width=350, height=40, font=ctk.CTkFont(size=14), placeholder_text="0")
        self.entry_sales_qty.grid(row=1, column=1, padx=20, pady=15, sticky="ew")

        input_frame.grid_columnconfigure(1, weight=1)

        self.lbl_sales_message = ctk.CTkLabel(input_frame, text='', text_color="orange")
        self.lbl_sales_message.grid(row=2, column=0, columnspan=2, pady=10)

        btn_frame = ctk.CTkFrame(frame)
        btn_frame.pack(pady=30)
        
        ctk.CTkButton(btn_frame, text="💾 Record Sale", command=self.record_sale, width=200, height=45, font=ctk.CTkFont(size=16)).pack(side="left", padx=20)

    def build_bill_tab(self):
        frame = ctk.CTkFrame(self.tab_bill, corner_radius=15)
        frame.pack(fill="both", expand=True, padx=30, pady=30)

        title = ctk.CTkLabel(frame, text="🧾 Generate Bill", font=ctk.CTkFont(size=24, weight="bold"))
        title.pack(pady=30)

        # Customer info
        cust_frame = ctk.CTkFrame(frame)
        cust_frame.pack(fill="x", padx=40, pady=10)

        ctk.CTkLabel(cust_frame, text="Customer Name:", font=ctk.CTkFont(size=16)).grid(row=0, column=0, sticky="w", padx=30, pady=15)
        self.entry_customer_name = ctk.CTkEntry(cust_frame, width=300, height=40, font=ctk.CTkFont(size=14))
        self.entry_customer_name.grid(row=0, column=1, padx=20, pady=15)

        ctk.CTkLabel(cust_frame, text="Customer Phone:", font=ctk.CTkFont(size=16)).grid(row=1, column=0, sticky="w", padx=30, pady=15)
        self.entry_customer_phone = ctk.CTkEntry(cust_frame, width=300, height=40, font=ctk.CTkFont(size=14))
        self.entry_customer_phone.grid(row=1, column=1, padx=20, pady=15)

        # Product selection
        prod_frame = ctk.CTkFrame(frame)
        prod_frame.pack(fill="x", padx=40, pady=10)

        ctk.CTkLabel(prod_frame, text="Product:", font=ctk.CTkFont(size=16)).grid(row=0, column=0, sticky="w", padx=30, pady=15)
        self.combo_bill_product = ctk.CTkComboBox(prod_frame, width=300, height=40, font=ctk.CTkFont(size=14), state="readonly")
        self.combo_bill_product.grid(row=0, column=1, padx=20, pady=15)

        ctk.CTkLabel(prod_frame, text="Quantity:", font=ctk.CTkFont(size=16)).grid(row=1, column=0, sticky="w", padx=30, pady=15)
        self.entry_bill_qty = ctk.CTkEntry(prod_frame, width=300, height=40, font=ctk.CTkFont(size=14))
        self.entry_bill_qty.grid(row=1, column=1, padx=20, pady=15)

        # Buttons
        btn_frame = ctk.CTkFrame(frame)
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(btn_frame, text="🧾 Generate Bill", command=self.generate_bill, width=200, height=45, font=ctk.CTkFont(size=16)).pack(side="left", padx=20)
        ctk.CTkButton(btn_frame, text="🖨️ Print Receipt", command=self.print_receipt, width=200, height=45, font=ctk.CTkFont(size=16)).pack(side="left", padx=20)

        # Receipt area
        receipt_frame = ctk.CTkFrame(frame, height=300)
        receipt_frame.pack(fill="both", expand=True, padx=40, pady=20)
        receipt_frame.pack_propagate(False)

        ctk.CTkLabel(receipt_frame, text="📄 Receipt Preview:", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=10)
        self.text_receipt = ctk.CTkTextbox(receipt_frame, height=250, font=ctk.CTkFont(family="Courier", size=13))
        self.text_receipt.pack(fill="both", expand=True, padx=20, pady=10)

    def build_report_tab(self):
        # Treeview
        tree_frame = ctk.CTkFrame(self.tab_report)
        tree_frame.pack(fill="both", expand=True, padx=20, pady=20)

        self.tree_report = ttk.Treeview(tree_frame, columns=('Product','Total Sold','Total Sales','Avg Price'), show='headings')
        self.tree_report.heading('Product', text='Product Name')
        self.tree_report.heading('Total Sold', text='Qty Sold')
        self.tree_report.heading('Total Sales', text='Total (₹)')
        self.tree_report.heading('Avg Price', text='Avg Price (₹)')
        
        self.tree_report.column('Product', width=250)
        self.tree_report.column('Total Sold', width=100)
        self.tree_report.column('Total Sales', width=150)
        self.tree_report.column('Avg Price', width=120)

        v_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree_report.yview)
        self.tree_report.configure(yscrollcommand=v_scrollbar.set)

        self.tree_report.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")

        # Buttons
        btn_frame = ctk.CTkFrame(self.tab_report)
        btn_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkButton(btn_frame, text="🔄 Refresh Report", command=self.populate_sales_report, width=150).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="📤 Export Report", command=self.export_report, width=150).pack(side="left", padx=10)

    # Database & Logic Methods
    def populate_products(self):
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute("SELECT id, name, price, quantity FROM products ORDER BY name")
        products = c.fetchall()
        conn.close()

        # Clear and populate inventory tree
        for i in self.tree_inv.get_children():
            self.tree_inv.delete(i)
            
        self.sales_product_map = {}
        self.bill_product_map = {}
        
        for p in products:
            low_stock = "⚠️" if p[3] < 10 else ""
            self.tree_inv.insert('', 'end', values=(p[0], p[1], f"₹{p[2]:.2f}", p[3], low_stock))
            
            display_name = f"{p[1]} (₹{p[2]:.2f}, Stock: {p[3]})"
            self.sales_product_map[display_name] = p
            self.bill_product_map[display_name] = p

        product_names = list(self.sales_product_map.keys())
        self.combo_sales_product.configure(values=product_names)
        self.combo_bill_product.configure(values=product_names)

        self.search_var.set("")

    def on_search(self, event=None):
        search_term = self.search_var.get().lower()
        for i in self.tree_inv.get_children():
            self.tree_inv.delete(i)
        
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute("SELECT id, name, price, quantity FROM products WHERE name LIKE ? ORDER BY name", (f'%{search_term}%',))
        products = c.fetchall()
        conn.close()
        
        for p in products:
            low_stock = "⚠️" if p[3] < 10 else ""
            self.tree_inv.insert('', 'end', values=(p[0], p[1], f"₹{p[2]:.2f}", p[3], low_stock))

    def add_product(self):
        try:
            name = self.entry_name.get().strip()
            price = float(self.entry_price.get().strip())
            quantity = int(self.entry_quantity.get().strip())
            
            if not name or price <= 0 or quantity < 0:
                raise ValueError("Invalid input")
                
        except ValueError:
            messagebox.showerror("❌ Error", "Please enter valid product name, positive price, and non-negative quantity!")
            return

        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute("INSERT INTO products (name, price, quantity) VALUES (?, ?, ?)", (name, price, quantity))
        conn.commit()
        conn.close()
        
        messagebox.showinfo("✅ Success", "Product added successfully!")
        self.clear_add_form()
        self.populate_products()

    def clear_add_form(self):
        self.entry_name.delete(0, "end")
        self.entry_price.delete(0, "end")
        self.entry_quantity.delete(0, "end")

    def record_sale(self):
        prod_str = self.combo_sales_product.get()
        qty_str = self.entry_sales_qty.get()
        
        if not prod_str or not qty_str:
            self.lbl_sales_message.configure(text="⚠️ Please select product and enter quantity!")
            return
            
        try:
            quantity = int(qty_str)
            product = self.sales_product_map[prod_str]
            
            if quantity <= 0 or quantity > product[3]:
                self.lbl_sales_message.configure(text="⚠️ Invalid quantity or insufficient stock!")
                return

            conn = sqlite3.connect(DATABASE)
            c = conn.cursor()
            new_qty = product[3] - quantity
            c.execute("UPDATE products SET quantity=? WHERE id=?", (new_qty, product[0]))
            
            sale_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            total_price = product[2] * quantity
            c.execute("INSERT INTO sales (product_id, quantity, sale_date, total_price, customer_name, customer_phone) VALUES (?, ?, ?, ?, ?, ?)",
                     (product[0], quantity, sale_date, total_price, "Walk-in Customer", "N/A"))
            conn.commit()
            conn.close()
            
            self.lbl_sales_message.configure(text="✅ Sale recorded successfully!", text_color="green")
            self.entry_sales_qty.delete(0, "end")
            self.populate_products()
            
        except ValueError:
            self.lbl_sales_message.configure(text="⚠️ Please enter valid quantity!", text_color="orange")

    def generate_bill(self):
        cust_name = self.entry_customer_name.get().strip()
        cust_phone = self.entry_customer_phone.get().strip()
        prod_str = self.combo_bill_product.get()
        qty_str = self.entry_bill_qty.get()

        if not all([cust_name, cust_phone, prod_str, qty_str]):
            messagebox.showerror("❌ Error", "Please fill all fields!")
            return
            
        try:
            quantity = int(qty_str)
            product = self.bill_product_map[prod_str]
            
            if quantity <= 0 or quantity > product[3]:
                messagebox.showerror("❌ Error", "Invalid quantity or insufficient stock!")
                return

            conn = sqlite3.connect(DATABASE)
            c = conn.cursor()
            new_qty = product[3] - quantity
            c.execute("UPDATE products SET quantity=? WHERE id=?", (new_qty, product[0]))
            
            sale_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            total_price = product[2] * quantity
            c.execute("INSERT INTO sales (product_id, quantity, sale_date, total_price, customer_name, customer_phone) VALUES (?, ?, ?, ?, ?, ?)",
                     (product[0], quantity, sale_date, total_price, cust_name, cust_phone))
            conn.commit()
            conn.close()

            # Generate receipt
            receipt = f"""
╔══════════════════════════════════════════════════════╗
║           🧾 INVENTORY & SALES RECEIPT               ║
╠══════════════════════════════════════════════════════╣
║ Date: {sale_date}                                    ║
║ Customer: {cust_name}                                ║
║ Phone: {cust_phone}                                  ║
╠══════════════════════════════════════════════════════╣
║ Product: {product[1]:<30}                            ║
║ Unit Price: ₹{product[2]:>6.2f} x {quantity:>2} =    ║
║ Total:     ₹{total_price:>6.2f}                      ║
╠══════════════════════════════════════════════════════╣
║               Thank you for your purchase! 🎉        ║
╚══════════════════════════════════════════════════════╝
            """
            
            self.text_receipt.delete("0.0", "end")
            self.text_receipt.insert("0.0", receipt)
            
            # Clear form
            self.entry_customer_name.delete(0, "end")
            self.entry_customer_phone.delete(0, "end")
            self.entry_bill_qty.delete(0, "end")
            self.combo_bill_product.set("")
            
            self.populate_products()
            messagebox.showinfo("✅ Success", "Bill generated successfully!")
            
        except ValueError:
            messagebox.showerror("❌ Error", "Please enter valid quantity!")

    def print_receipt(self):
        receipt_text = self.text_receipt.get("0.0", "end").strip()
        if not receipt_text:
            messagebox.showwarning("⚠️ Warning", "No receipt to print!")
            return
            
        file_path = f"receipt_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(receipt_text)
            
        try:
            if os.name == 'nt':  # Windows
                os.startfile(file_path, "print")
            else:
                messagebox.showinfo("ℹ️ Info", f"Receipt saved to {file_path}\nPlease print manually.")
        except Exception as e:
            messagebox.showerror("❌ Error", f"Print error: {str(e)}")

    def populate_sales_report(self):
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute('''SELECT products.name, 
                            COALESCE(SUM(sales.quantity), 0) as total_sold,
                            COALESCE(SUM(sales.total_price), 0) as total_sales,
                            CASE 
                                WHEN COALESCE(SUM(sales.quantity), 0) > 0 
                                THEN ROUND(COALESCE(SUM(sales.total_price), 0) / COALESCE(SUM(sales.quantity), 0), 2)
                                ELSE 0 
                            END as avg_price
                     FROM products 
                     LEFT JOIN sales ON products.id = sales.product_id
                     GROUP BY products.id, products.name
                     ORDER BY total_sales DESC''')
        report = c.fetchall()
        conn.close()

        for i in self.tree_report.get_children():
            self.tree_report.delete(i)
            
        for row in report:
            self.tree_report.insert('', 'end', values=(row[0], row[1], f"₹{row[2]:.2f}", f"₹{row[3]:.2f}"))

    def export_inventory(self):
        import csv
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute("SELECT * FROM products")
        products = c.fetchall()
        conn.close()
        
        with open('inventory_export.csv', 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['ID', 'Name', 'Price', 'Quantity'])
            writer.writerows(products)
        messagebox.showinfo("✅ Success", "Inventory exported to inventory_export.csv!")

    def export_report(self):
        import csv
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute('''SELECT products.name, SUM(sales.quantity), SUM(sales.total_price)
                     FROM sales JOIN products ON sales.product_id = products.id
                     GROUP BY products.name''')
        report = c.fetchall()
        conn.close()
        
        with open('sales_report.csv', 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Product', 'Total Sold', 'Total Sales'])
            writer.writerows(report)
        messagebox.showinfo("✅ Success", "Report exported to sales_report.csv!")

if __name__ == '__main__':
    app = InventoryApp()
    app.mainloop()
