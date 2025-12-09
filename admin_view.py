import customtkinter as ctk
from tkinter import messagebox, filedialog
from PIL import Image
import shutil
import os
import time
from data_manager import DataManager

class AdminView(ctk.CTkFrame):
    # --- GIỮ NGUYÊN DANH SÁCH HÃNG A-Z CỦA BẠN ---
    CATEGORIES = [
        "Tất cả",
        "361 Degrees", "Adidas", "Altra", "Alexander McQueen", "Ananas", "Anta", "Asics",
        "Babolat", "Balenciaga", "Biti's", "Bitis Hunter", "Brooks", "Champion", "Columbia", "Converse",
        "Diadora", "Fila", "Gucci", "Hoka One One", "Jordan", "Kappa", "Keen", "K-Swiss", "Lacoste",
        "Li-Ning", "Lotto", "Louis Vuitton", "Merrell", "Mizuno", "New Balance", "Nike", "On Running",
        "Onitsuka Tiger", "Peak", "Puma", "Reebok", "Salomon", "Saucony", "Skechers", "The North Face",
        "Thượng Đình", "Timberland", "Under Armour", "Vans", "Victor", "Y-3", "Yonex",
        "Khác"
    ]

    # --- THÊM DANH SÁCH MÔN THỂ THAO (MỚI) ---
    SPORTS = [
        "Khác", "Bóng đá", "Cầu lông", "Bóng rổ", "Chạy bộ", 
        "Tennis", "Bóng chuyền", "Gym/Training", "Đi chơi (Casual)"
    ]

    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.db_products = DataManager('products.json')
        self.db_orders = DataManager('orders.json')
        self.db_chats = DataManager('chats.json')
        
        # --- LAYOUT CHÍNH (GIỮ NGUYÊN) ---
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        ctk.CTkLabel(self.sidebar, text="ADMIN MANAGER", font=("Arial", 20, "bold")).pack(pady=30)
        ctk.CTkButton(self.sidebar, text="Đăng xuất", fg_color="#FF5555", 
                      command=self.controller.show_role_selection).pack(side="bottom", pady=20, padx=20)

        # Tabs
        self.tabs = ctk.CTkTabview(self)
        self.tabs.grid(row=0, column=1, sticky="nsew", padx=20, pady=10)
        
        self.tab_pro = self.tabs.add("📦 KHO HÀNG")
        self.tab_ord = self.tabs.add("📝 ĐƠN HÀNG")
        self.tab_chat = self.tabs.add("💬 CSKH (CHAT)")
        
        self.setup_product_tab()
        self.setup_order_tab()
        self.setup_chat_tab()

    # ========================== TAB 1: SẢN PHẨM (CẬP NHẬT TÍNH NĂNG MỚI) ==========================
    def setup_product_tab(self):
        top_frame = ctk.CTkFrame(self.tab_pro, fg_color="transparent")
        top_frame.pack(fill="x", pady=5)
        
        ctk.CTkLabel(top_frame, text="Quản lý sản phẩm", font=("Arial", 16, "bold")).pack(side="left")
        
        ctk.CTkButton(top_frame, text="+ Thêm Giày Mới", fg_color="#2CC985", 
                                command=lambda: self.product_dialog("add")).pack(side="right")
        
        self.pro_frame = ctk.CTkScrollableFrame(self.tab_pro)
        self.pro_frame.pack(fill="both", expand=True, pady=10)
        
        self.update_product_table()

    def update_product_table(self):
        for w in self.pro_frame.winfo_children(): w.destroy()
        products = self.db_products.load_data()
        
        # --- HEADER BẢNG (THÊM CỘT GIẢM GIÁ & MÔN) ---
        header = ctk.CTkFrame(self.pro_frame, fg_color="transparent")
        header.pack(fill="x", pady=2)
        
        ctk.CTkLabel(header, text="Ảnh", width=50, font=("Arial", 12, "bold")).pack(side="left")
        ctk.CTkLabel(header, text="Tên Giày", width=160, font=("Arial", 12, "bold"), anchor="w").pack(side="left", padx=5)
        ctk.CTkLabel(header, text="Hãng/Môn", width=100, font=("Arial", 12, "bold"), anchor="w").pack(side="left", padx=5) # Gộp cột
        ctk.CTkLabel(header, text="Giá gốc", width=80, font=("Arial", 12, "bold")).pack(side="left")
        ctk.CTkLabel(header, text="Giảm", width=50, font=("Arial", 12, "bold"), text_color="red").pack(side="left") # Cột mới
        ctk.CTkLabel(header, text="Thao tác", width=100, font=("Arial", 12, "bold")).pack(side="right", padx=10)

        ctk.CTkFrame(self.pro_frame, height=2, fg_color="gray50").pack(fill="x", pady=5)

        # --- DỮ LIỆU ---
        for p in products:
            row = ctk.CTkFrame(self.pro_frame, fg_color=("gray85", "gray25"))
            row.pack(fill="x", pady=2)
            
            # Ảnh
            if os.path.exists(p.get('image', '')):
                try:
                    img = ctk.CTkImage(Image.open(p['image']), size=(40, 40))
                    ctk.CTkLabel(row, text="", image=img, width=50).pack(side="left", padx=5)
                except: ctk.CTkLabel(row, text="No IMG", width=50).pack(side="left")
            else: ctk.CTkLabel(row, text="No IMG", width=50).pack(side="left")
            
            # Tên
            ctk.CTkLabel(row, text=p['name'], width=160, anchor="w").pack(side="left", padx=5)
            
            # Hãng + Môn (Hiển thị 2 dòng)
            cat_sport = f"{p.get('category', 'Khác')}\n({p.get('sport', '---')})"
            ctk.CTkLabel(row, text=cat_sport, width=100, anchor="w", font=("Arial", 11)).pack(side="left", padx=5)

            # Giá
            ctk.CTkLabel(row, text=f"{int(p['price']):,} đ", width=80, text_color="green").pack(side="left")
            
            # Giảm giá (Mới)
            discount = p.get('discount', 0)
            lbl_disc = ctk.CTkLabel(row, text=f"-{discount}%", width=50, text_color="red" if discount > 0 else "gray")
            lbl_disc.pack(side="left")
            
            # Nút thao tác
            ctk.CTkButton(row, text="Xóa", width=50, fg_color="red", 
                          command=lambda x=p: self.delete_product(x)).pack(side="right", padx=2)
            ctk.CTkButton(row, text="Sửa", width=50, 
                          command=lambda x=p: self.product_dialog("edit", x)).pack(side="right", padx=2)

    def product_dialog(self, mode, product=None):
        win = ctk.CTkToplevel(self)
        win.title("Thêm/Sửa Sản Phẩm")
        win.geometry("500x750") # Tăng chiều cao
        win.grab_set() 

        # --- FORM NHẬP LIỆU (Đã thêm Môn & Giảm giá) ---
        
        ctk.CTkLabel(win, text="Mã giày (SKU):").pack(pady=(10, 2))
        entry_code = ctk.CTkEntry(win, width=300)
        entry_code.pack()

        ctk.CTkLabel(win, text="Tên giày:").pack(pady=(10, 2))
        entry_name = ctk.CTkEntry(win, width=300)
        entry_name.pack()

        # [MỚI] Hàng ngang chứa Hãng và Môn thể thao
        row_cat = ctk.CTkFrame(win, fg_color="transparent")
        row_cat.pack(pady=5)
        
        # Hãng
        ctk.CTkLabel(row_cat, text="Hãng giày:").grid(row=0, column=0, padx=5)
        combo_cat = ctk.CTkComboBox(row_cat, width=140, values=self.CATEGORIES[1:]) 
        combo_cat.grid(row=1, column=0, padx=5)
        
        # Môn thể thao (Mới)
        ctk.CTkLabel(row_cat, text="Môn thể thao:").grid(row=0, column=1, padx=5)
        combo_sport = ctk.CTkComboBox(row_cat, width=140, values=self.SPORTS)
        combo_sport.grid(row=1, column=1, padx=5)

        # [CŨ] Hàng ngang Số lượng và Giá
        row_price = ctk.CTkFrame(win, fg_color="transparent")
        row_price.pack(pady=5)

        ctk.CTkLabel(row_price, text="Số lượng:").grid(row=0, column=0, padx=5)
        entry_qty = ctk.CTkEntry(row_price, width=140)
        entry_qty.grid(row=1, column=0, padx=5)

        ctk.CTkLabel(row_price, text="Giá bán (VNĐ):").grid(row=0, column=1, padx=5)
        entry_price = ctk.CTkEntry(row_price, width=140)
        entry_price.grid(row=1, column=1, padx=5)

        # [MỚI] Giảm giá
        ctk.CTkLabel(win, text="Giảm giá (%):", text_color="red").pack(pady=(10, 2))
        entry_discount = ctk.CTkEntry(win, width=300, placeholder_text="Nhập số (0-100)")
        entry_discount.pack()

        # Ảnh
        ctk.CTkLabel(win, text="Hình ảnh:").pack(pady=(10, 2))
        entry_img = ctk.CTkEntry(win, width=300)
        entry_img.pack()
        
        def choose_img():
            path = filedialog.askopenfilename(filetypes=[("Image", "*.jpg *.png *.jpeg")])
            if path: entry_img.delete(0, "end"); entry_img.insert(0, path)
        ctk.CTkButton(win, text="Chọn ảnh", width=100, command=choose_img).pack(pady=5)

        # Đổ dữ liệu cũ vào nếu là chế độ Sửa
        if product:
            entry_code.insert(0, product.get('code', ''))
            entry_name.insert(0, product['name'])
            combo_cat.set(product.get('category', 'Khác'))
            combo_sport.set(product.get('sport', 'Khác')) # Set môn cũ
            entry_qty.insert(0, str(product.get('quantity', 0)))
            entry_price.insert(0, str(product['price']))
            entry_discount.insert(0, str(product.get('discount', 0))) # Set giảm giá cũ
            entry_img.insert(0, product.get('image', ''))
        else:
            entry_qty.insert(0, "100")
            entry_discount.insert(0, "0")
            combo_sport.set("Khác")

        def save():
            code = entry_code.get().strip()
            name = entry_name.get().strip()
            cat = combo_cat.get()
            sport = combo_sport.get() # Lấy giá trị môn
            
            try:
                price = int(entry_price.get())
                quantity = int(entry_qty.get())
                discount = int(entry_discount.get()) # Lấy giá trị giảm giá
                if discount < 0 or discount > 100: raise ValueError
            except:
                return messagebox.showerror("Lỗi", "Giá, Số lượng, % Giảm giá phải là số hợp lệ!")

            if not code or not name: return messagebox.showerror("Lỗi", "Thiếu tên hoặc mã!")

            # Xử lý ảnh
            img_path = entry_img.get()
            final_img_path = img_path
            if img_path and os.path.exists(img_path) and "images" not in img_path:
                if not os.path.exists("images"): os.makedirs("images")
                new_name = f"img_{int(time.time())}.{img_path.split('.')[-1]}"
                final_img_path = f"images/{new_name}"
                try: shutil.copy(img_path, final_img_path)
                except: pass

            pro_list = self.db_products.load_data()
            
            # Tạo object mới
            p_data = {
                "id": int(time.time()) if mode == "add" else product['id'],
                "code": code,
                "name": name,
                "category": cat,
                "sport": sport,       # Lưu môn thể thao
                "quantity": quantity,
                "price": price,
                "discount": discount, # Lưu % giảm giá
                "image": final_img_path
            }
            
            if mode == "add":
                if any(p.get('code') == code for p in pro_list):
                    return messagebox.showerror("Lỗi", "Trùng mã giày!")
                pro_list.append(p_data)
            else:
                for idx, p in enumerate(pro_list):
                    if p['id'] == product['id']:
                        pro_list[idx] = p_data
                        break
            
            self.db_products.save_data(pro_list)
            self.update_product_table()
            win.destroy()
            messagebox.showinfo("Thành công", "Đã lưu sản phẩm!")

        ctk.CTkButton(win, text="LƯU DỮ LIỆU", fg_color="#2CC985", width=300, height=40, command=save).pack(pady=20)

    def delete_product(self, product):
        if messagebox.askyesno("Xác nhận", f"Xóa giày: {product['name']}?"):
            products = self.db_products.load_data()
            new_list = [p for p in products if p['id'] != product['id']]
            self.db_products.save_data(new_list)
            self.update_product_table()

    # ========================== TAB 2: ĐƠN HÀNG (GIỮ NGUYÊN) ==========================
    def setup_order_tab(self):
        btn_refresh = ctk.CTkButton(self.tab_ord, text="🔄 Làm mới", command=self.update_order_table)
        btn_refresh.pack(pady=10, anchor="e")
        self.ord_frame = ctk.CTkScrollableFrame(self.tab_ord)
        self.ord_frame.pack(fill="both", expand=True)
        self.update_order_table()

    def update_order_table(self):
        for w in self.ord_frame.winfo_children(): w.destroy()
        orders = self.db_orders.load_data()
        
        if not orders: ctk.CTkLabel(self.ord_frame, text="Chưa có đơn hàng").pack(pady=20); return

        for o in reversed(orders):
            color = "#F39C12" if o['status'] == "Chờ xác nhận" else "#27AE60"
            if o['status'] == "Đã giao": color = "gray"
            
            card = ctk.CTkFrame(self.ord_frame, fg_color=("gray90", "gray20"))
            card.pack(fill="x", pady=5, padx=5)
            
            ctk.CTkLabel(card, text=f"Đơn: {o['id']} | Khách: {o['customer']}", font=("Arial", 13, "bold")).pack(anchor="w", padx=10)
            ctk.CTkLabel(card, text=f"Tổng: {o['total']:,} VNĐ | {o['status']}", text_color=color).pack(anchor="w", padx=10)
            
            if o['status'] == "Chờ xác nhận":
                ctk.CTkButton(card, text="✅ Duyệt đơn", height=30, fg_color="#27AE60", 
                              command=lambda x=o: self.change_status(x, "Đang giao")).pack(pady=5, padx=10, anchor="e")
            elif o['status'] == "Đang giao":
                ctk.CTkButton(card, text="🏁 Hoàn thành", height=30, fg_color="#2980B9", 
                              command=lambda x=o: self.change_status(x, "Đã giao")).pack(pady=5, padx=10, anchor="e")

    def change_status(self, order, new_status):
        orders = self.db_orders.load_data()
        for o in orders:
            if o['id'] == order['id']: o['status'] = new_status; break
        self.db_orders.save_data(orders); self.update_order_table()

    # ========================== TAB 3: CHAT (GIỮ NGUYÊN) ==========================
    def setup_chat_tab(self):
        self.chat_container = ctk.CTkFrame(self.tab_chat)
        self.chat_container.pack(fill="both", expand=True)
        
        self.user_list_frame = ctk.CTkScrollableFrame(self.chat_container, width=180, label_text="DS Khách hàng")
        self.user_list_frame.pack(side="left", fill="y", padx=5, pady=5)
        
        self.chat_box_frame = ctk.CTkFrame(self.chat_container)
        self.chat_box_frame.pack(side="right", fill="both", expand=True, padx=5, pady=5)
        
        self.chat_display = ctk.CTkTextbox(self.chat_box_frame, state="disabled")
        self.chat_display.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.chat_entry = ctk.CTkEntry(self.chat_box_frame, placeholder_text="Nhập tin nhắn...")
        self.chat_entry.pack(fill="x", padx=5, pady=5)
        self.chat_entry.bind("<Return>", self.admin_send_msg)
        
        self.selected_user_chat = None
        ctk.CTkButton(self.user_list_frame, text="🔄 Làm mới", command=self.load_user_list).pack(pady=5)
        self.load_user_list()

    def load_user_list(self):
        for w in self.user_list_frame.winfo_children(): 
            if isinstance(w, ctk.CTkButton) and w._text != "🔄 Làm mới": w.destroy()
        chats = self.db_chats.load_data()
        users = list(set([c['username'] for c in chats if 'username' in c]))
        for u in users:
            ctk.CTkButton(self.user_list_frame, text=f"👤 {u}", fg_color="gray50", 
                          command=lambda x=u: self.select_user(x)).pack(pady=2, fill="x")

    def select_user(self, username):
        self.selected_user_chat = username
        self.chat_display.configure(state="normal"); self.chat_display.delete("1.0", "end")
        chats = self.db_chats.load_data()
        user_msgs = [c for c in chats if c.get('username') == username or c.get('to') == username]
        for c in user_msgs:
            role = "Khách" if c['sender'] == 'user' else "ADMIN"
            self.chat_display.insert("end", f"[{c.get('time','')}] {role}: {c['msg']}\n")
        self.chat_display.see("end"); self.chat_display.configure(state="disabled")

    def admin_send_msg(self, event=None):
        if not self.selected_user_chat: return messagebox.showerror("Lỗi", "Chọn khách hàng trước!")
        msg = self.chat_entry.get()
        if msg:
            chats = self.db_chats.load_data()
            chats.append({"to": self.selected_user_chat, "sender": "admin", "msg": msg, "time": time.strftime("%H:%M")})
            self.db_chats.save_data(chats); self.chat_entry.delete(0, "end"); self.select_user(self.selected_user_chat)