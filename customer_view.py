import customtkinter as ctk
from tkinter import messagebox, filedialog
from PIL import Image
import os
import shutil
import time
from data_manager import DataManager

class CustomerView(ctk.CTkFrame):
    # --- DANH SÁCH BỘ LỌC (Đồng bộ với Admin) ---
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

    # Danh sách Môn thể thao (Mới)
    SPORTS = [
        "Tất cả", "Bóng đá", "Cầu lông", "Bóng rổ", "Chạy bộ", 
        "Tennis", "Bóng chuyền", "Gym/Training", "Đi chơi (Casual)", "Khác"
    ]
    
    # Danh sách Mức giá (Mới)
    PRICE_RANGES = [
        "Tất cả", 
        "Dưới 1 triệu", 
        "1 triệu - 3 triệu", 
        "Trên 3 triệu"
    ]

    def __init__(self, parent, controller, user_info):
        super().__init__(parent)
        self.controller = controller
        self.user = user_info
        
        # --- KẾT NỐI DATABASE ---
        self.db_products = DataManager('products.json')
        self.db_orders = DataManager('orders.json')
        self.db_chats = DataManager('chats.json')
        self.db_users = DataManager('users.json')
        
        self.cart = [] 

        # --- LAYOUT CHÍNH ---
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # 1. SIDEBAR (GIỮ NGUYÊN)
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.setup_sidebar()

        # 2. MAIN CONTENT
        self.tabs = ctk.CTkTabview(self, fg_color="transparent")
        self.tabs.grid(row=0, column=1, sticky="nsew", padx=20, pady=10)

        self.tab_shop = self.tabs.add("🛍️ MUA SẮM")
        self.tab_cart = self.tabs.add("🛒 GIỎ HÀNG")
        self.tab_history = self.tabs.add("📦 ĐƠN MUA")
        self.tab_profile = self.tabs.add("👤 TÀI KHOẢN")
        self.tab_support = self.tabs.add("💬 HỖ TRỢ")

        self.setup_shop_tab()
        self.setup_cart_tab()
        self.setup_history_tab()
        self.setup_profile_tab()
        self.setup_support_tab()

    # ======================== SIDEBAR (GIỮ NGUYÊN) ========================
    def setup_sidebar(self):
        for w in self.sidebar.winfo_children(): w.destroy()
        
        # Avatar logic
        avatar_path = self.user.get('avatar', '')
        if avatar_path and os.path.exists(avatar_path):
            try:
                img = ctk.CTkImage(Image.open(avatar_path), size=(100, 100))
                ctk.CTkLabel(self.sidebar, text="", image=img).pack(pady=(30, 10))
            except: ctk.CTkLabel(self.sidebar, text="👤", font=("Arial", 40)).pack(pady=(30, 10))
        else: ctk.CTkLabel(self.sidebar, text="👤", font=("Arial", 40)).pack(pady=(30, 10))

        ctk.CTkLabel(self.sidebar, text=f"Xin chào,\n{self.user['fullname']}", font=("Arial", 16, "bold")).pack(pady=5)
        ctk.CTkFrame(self.sidebar, height=2, fg_color="gray50").pack(fill="x", pady=20, padx=20)
        ctk.CTkButton(self.sidebar, text="Đăng xuất", fg_color="#E74C3C", command=self.controller.show_role_selection).pack(side="bottom", pady=30, padx=20, fill="x")

    # ======================== TAB 1: SHOP (NÂNG CẤP) ========================
    def setup_shop_tab(self):
        # Header chứa bộ lọc
        header = ctk.CTkFrame(self.tab_shop, fg_color="transparent")
        header.pack(fill="x", pady=5)
        
        # Dòng 1: Tìm kiếm
        row1 = ctk.CTkFrame(header, fg_color="transparent")
        row1.pack(fill="x", pady=2)
        
        self.search_var = ctk.StringVar()
        self.search_var.trace("w", self.update_shop_list)
        ctk.CTkEntry(row1, textvariable=self.search_var, width=300, placeholder_text="Tìm tên giày...").pack(side="left")
        ctk.CTkButton(row1, text="🔄 Làm mới", width=80, command=self.update_shop_list).pack(side="right")

        # Dòng 2: Các bộ lọc (Hãng, Môn, Giá)
        row2 = ctk.CTkFrame(header, fg_color="transparent")
        row2.pack(fill="x", pady=5)
        
        # Lọc Hãng
        ctk.CTkLabel(row2, text="Hãng:").pack(side="left", padx=(0, 5))
        self.filter_brand = ctk.CTkComboBox(row2, values=self.CATEGORIES, width=120, command=self.update_shop_list)
        self.filter_brand.set("Tất cả")
        self.filter_brand.pack(side="left", padx=5)

        # Lọc Môn (Mới)
        ctk.CTkLabel(row2, text="Môn:").pack(side="left", padx=(10, 5))
        self.filter_sport = ctk.CTkComboBox(row2, values=self.SPORTS, width=120, command=self.update_shop_list)
        self.filter_sport.set("Tất cả")
        self.filter_sport.pack(side="left", padx=5)

        # Lọc Giá (Mới)
        ctk.CTkLabel(row2, text="Giá:").pack(side="left", padx=(10, 5))
        self.filter_price = ctk.CTkComboBox(row2, values=self.PRICE_RANGES, width=150, command=self.update_shop_list)
        self.filter_price.set("Tất cả")
        self.filter_price.pack(side="left", padx=5)

        # Grid hiển thị sản phẩm
        self.shop_frame = ctk.CTkScrollableFrame(self.tab_shop)
        self.shop_frame.pack(fill="both", expand=True, pady=10)
        self.update_shop_list()

    def update_shop_list(self, *args):
        for w in self.shop_frame.winfo_children(): w.destroy()
        products = self.db_products.load_data()
        
        # Lấy giá trị các bộ lọc
        keyword = self.search_var.get().lower()
        f_brand = self.filter_brand.get()
        f_sport = self.filter_sport.get()
        f_price = self.filter_price.get()
        
        filtered = []
        for p in products:
            # Tính giá thực tế sau khi giảm
            discount = p.get('discount', 0)
            real_price = p['price'] * (1 - discount/100)

            # 1. Kiểm tra từ khóa
            match_key = keyword in p['name'].lower() or keyword in p.get('code','').lower()
            
            # 2. Kiểm tra Hãng
            match_brand = (f_brand == "Tất cả") or (p.get('category') == f_brand)
            
            # 3. Kiểm tra Môn (Mới)
            match_sport = (f_sport == "Tất cả") or (p.get('sport') == f_sport)
            
            # 4. Kiểm tra Giá (Mới)
            match_price = True
            if f_price == "Dưới 1 triệu": match_price = real_price < 1000000
            elif f_price == "1 triệu - 3 triệu": match_price = 1000000 <= real_price <= 3000000
            elif f_price == "Trên 3 triệu": match_price = real_price > 3000000

            if match_key and match_brand and match_sport and match_price:
                filtered.append(p)
        
        # Vẽ giao diện Grid
        row, col = 0, 0
        for p in filtered:
            self.create_product_card(p, row, col)
            col += 1
            if col > 2: col = 0; row += 1

    def create_product_card(self, p, r, c):
        card = ctk.CTkFrame(self.shop_frame, fg_color=("white", "gray20"))
        card.grid(row=r, column=c, padx=10, pady=10, sticky="ew")
        
        # Ảnh
        if os.path.exists(p.get('image', '')):
            try:
                img = ctk.CTkImage(Image.open(p['image']), size=(140, 120))
                ctk.CTkLabel(card, text="", image=img).pack(pady=5)
            except: ctk.CTkLabel(card, text="No IMG", height=120).pack()
        else: ctk.CTkLabel(card, text="No IMG", height=120).pack()
        
        # Tên & Thông tin
        ctk.CTkLabel(card, text=p['name'], font=("Arial", 14, "bold"), wraplength=180).pack(padx=5)
        
        # Hiển thị Hãng | Môn
        info_text = f"{p.get('category','Khác')} | {p.get('sport','Casual')}"
        ctk.CTkLabel(card, text=info_text, font=("Arial", 11), text_color="gray").pack()
        
        # --- LOGIC GIÁ & GIẢM GIÁ (QUAN TRỌNG) ---
        discount = p.get('discount', 0)
        origin_price = p['price']
        
        if discount > 0:
            final_price = int(origin_price * (1 - discount/100))
            
            # Khung chứa giá
            price_container = ctk.CTkFrame(card, fg_color="transparent")
            price_container.pack(pady=5)
            
            # Giá cũ (Màu xám, font gạch ngang 'overstrike')
            ctk.CTkLabel(price_container, text=f"{origin_price:,}đ", text_color="gray", 
                         font=("Arial", 12, "overstrike")).pack(side="left", padx=5)
            
            # Giá mới (To, Đậm, Đỏ)
            ctk.CTkLabel(price_container, text=f"{final_price:,}đ", text_color="#E74C3C", 
                         font=("Arial", 16, "bold")).pack(side="left")
            
            # Tag giảm giá
            ctk.CTkLabel(card, text=f"🔥 GIẢM {discount}% 🔥", fg_color="#E74C3C", text_color="white",
                         corner_radius=5, font=("Arial", 11, "bold")).pack(pady=2)
        else:
            final_price = origin_price
            ctk.CTkLabel(card, text=f"{final_price:,} VNĐ", text_color="#2CC985", 
                         font=("Arial", 14, "bold")).pack(pady=5)

        # Nút Mua
        state = "normal" if p.get('quantity', 0) > 0 else "disabled"
        text_btn = "Thêm vào giỏ" if p.get('quantity', 0) > 0 else "Hết hàng"
        
        # Truyền final_price vào giỏ hàng để tính đúng tiền
        ctk.CTkButton(card, text=text_btn, state=state, fg_color="#3498DB",
                      command=lambda: self.add_to_cart(p, final_price)).pack(pady=10, padx=10)

    def add_to_cart(self, product, final_price):
        # Tạo bản sao sản phẩm để lưu giá thực tế lúc mua
        item = product.copy()
        item['final_price'] = final_price 
        self.cart.append(item)
        self.update_cart_tab()
        messagebox.showinfo("Thành công", f"Đã thêm {product['name']} vào giỏ!")

    # ======================== TAB 2: CART (CẬP NHẬT TÍNH TIỀN) ========================
    def setup_cart_tab(self):
        self.cart_container = ctk.CTkFrame(self.tab_cart, fg_color="transparent")
        self.cart_container.pack(fill="both", expand=True)
        
        self.cart_list = ctk.CTkScrollableFrame(self.cart_container, label_text="Danh sách sản phẩm")
        self.cart_list.pack(fill="both", expand=True, pady=5)
        
        self.cart_footer = ctk.CTkFrame(self.cart_container, height=60)
        self.cart_footer.pack(fill="x", pady=5)
        
        self.lbl_total = ctk.CTkLabel(self.cart_footer, text="Tổng tiền: 0 VNĐ", font=("Arial", 16, "bold"), text_color="#E67E22")
        self.lbl_total.pack(side="left", padx=20)
        
        ctk.CTkButton(self.cart_footer, text="Thanh Toán Ngay", fg_color="#27AE60", 
                      command=self.checkout).pack(side="right", padx=20, pady=10)

    def update_cart_tab(self):
        for w in self.cart_list.winfo_children(): w.destroy()
        total = 0
        if not self.cart:
            ctk.CTkLabel(self.cart_list, text="Giỏ hàng trống!").pack(pady=20)
        
        for idx, item in enumerate(self.cart):
            row = ctk.CTkFrame(self.cart_list)
            row.pack(fill="x", pady=2, padx=5)
            
            ctk.CTkLabel(row, text=f"{idx+1}.", width=30).pack(side="left")
            ctk.CTkLabel(row, text=item['name'], font=("Arial", 12, "bold"), anchor="w").pack(side="left", padx=10, fill="x", expand=True)
            
            # Hiển thị giá (Giá này là giá đã giảm được truyền từ bên Shop qua)
            price = item.get('final_price', item['price'])
            ctk.CTkLabel(row, text=f"{price:,} đ", text_color="green").pack(side="left", padx=10)
            
            ctk.CTkButton(row, text="❌", width=30, fg_color="red", command=lambda x=idx: self.remove_from_cart(x)).pack(side="right", padx=5)
            total += price
        self.lbl_total.configure(text=f"Tổng tiền: {total:,} VNĐ")

    def remove_from_cart(self, index):
        if 0 <= index < len(self.cart):
            del self.cart[index]
            self.update_cart_tab()

    def checkout(self):
        if not self.cart: return messagebox.showwarning("Lỗi", "Giỏ hàng trống!")
        address = self.user.get('address', '')
        phone = self.user.get('phone', '')
        
        if not address or not phone:
            messagebox.showerror("Thiếu thông tin", "Vui lòng cập nhật Địa chỉ & SĐT ở tab 'TÀI KHOẢN' trước!")
            self.tabs.set("👤 TÀI KHOẢN")
            return

        # Tính tổng dựa trên giá cuối cùng (đã giảm)
        total = sum(p.get('final_price', p['price']) for p in self.cart)
        
        if messagebox.askyesno("Xác nhận", f"Giao tới: {address}\nSĐT: {phone}\n\nTổng thanh toán: {total:,} VNĐ\nBạn chắc chắn muốn đặt hàng?"):
            orders = self.db_orders.load_data()
            orders.append({
                "id": f"OD{int(time.time())}",
                "customer": self.user['fullname'],
                "username": self.user['username'],
                "phone": phone, "address": address,
                "items": [p['name'] for p in self.cart],
                "item_details": [{"id": p['id'], "name": p['name'], "price": p.get('final_price', p['price'])} for p in self.cart],
                "total": total,
                "status": "Chờ xác nhận",
                "date": time.strftime("%Y-%m-%d %H:%M:%S")
            })
            self.db_orders.save_data(orders)
            self.cart = []
            self.update_cart_tab()
            self.update_history_tab()
            self.tabs.set("📦 ĐƠN MUA")
            messagebox.showinfo("Thành công", "Đơn hàng đã được gửi!")

    # ======================== TAB 3: HISTORY (GIỮ NGUYÊN) ========================
    def setup_history_tab(self):
        ctk.CTkButton(self.tab_history, text="🔄 Cập nhật trạng thái", command=self.update_history_tab).pack(pady=5, anchor="e")
        self.history_list = ctk.CTkScrollableFrame(self.tab_history)
        self.history_list.pack(fill="both", expand=True)
        self.update_history_tab()

    def update_history_tab(self):
        for w in self.history_list.winfo_children(): w.destroy()
        orders = self.db_orders.load_data()
        my_orders = [o for o in orders if o.get('username') == self.user['username']]
        
        if not my_orders: ctk.CTkLabel(self.history_list, text="Bạn chưa có đơn hàng nào.").pack(pady=20); return

        for o in reversed(my_orders):
            card = ctk.CTkFrame(self.history_list, fg_color=("gray90", "gray20"))
            card.pack(fill="x", pady=5, padx=5)
            
            ctk.CTkLabel(card, text=f"Đơn hàng: {o['id']} ({o['date']})", font=("Arial", 12, "bold")).pack(anchor="w", padx=10, pady=2)
            ctk.CTkLabel(card, text=", ".join(o['items']), anchor="w").pack(fill="x", padx=10)
            
            footer = ctk.CTkFrame(card, fg_color="transparent")
            footer.pack(fill="x", padx=10, pady=5)
            ctk.CTkLabel(footer, text=f"Tổng: {o['total']:,} VNĐ", text_color="#E67E22", font=("Arial", 12, "bold")).pack(side="left")
            
            st = o['status']
            col = "#F39C12" if st == "Chờ xác nhận" else ("#2980B9" if st == "Đang giao" else "#27AE60")
            ctk.CTkLabel(footer, text=st.upper(), text_color=col, font=("Arial", 12, "bold")).pack(side="right")

    # ======================== TAB 4: PROFILE (GIỮ NGUYÊN) ========================
    def setup_profile_tab(self):
        for w in self.tab_profile.winfo_children(): w.destroy()
        
        container = ctk.CTkFrame(self.tab_profile, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Cột trái: Avatar + Thống kê
        left_col = ctk.CTkFrame(container, width=250); left_col.pack(side="left", fill="y", padx=10)
        self.profile_avatar_label = ctk.CTkLabel(left_col, text="")
        self.profile_avatar_label.pack(pady=20)
        self.load_avatar_preview(self.user.get('avatar'))
        ctk.CTkButton(left_col, text="Đổi Avatar", width=120, command=self.change_avatar).pack(pady=5)
        
        # Thống kê
        orders = [o for o in self.db_orders.load_data() if o.get('username') == self.user['username']]
        ctk.CTkLabel(left_col, text=f"Đã mua: {len(orders)} đơn\nTổng tiền: {sum(o['total'] for o in orders):,} VNĐ", font=("Arial", 14)).pack(pady=30)

        # Cột phải: Form
        right_col = ctk.CTkFrame(container); right_col.pack(side="right", fill="both", expand=True, padx=10)
        ctk.CTkLabel(right_col, text="THÔNG TIN CÁ NHÂN", font=("Arial", 20, "bold")).pack(pady=20)
        
        self.entry_fullname = ctk.CTkEntry(right_col, placeholder_text="Họ tên"); self.entry_fullname.pack(fill="x", padx=30, pady=10)
        self.entry_fullname.insert(0, self.user.get('fullname', ''))
        
        self.entry_phone = ctk.CTkEntry(right_col, placeholder_text="Số điện thoại (*)"); self.entry_phone.pack(fill="x", padx=30, pady=10)
        self.entry_phone.insert(0, self.user.get('phone', ''))
        
        self.entry_address = ctk.CTkEntry(right_col, placeholder_text="Địa chỉ (*)"); self.entry_address.pack(fill="x", padx=30, pady=10)
        self.entry_address.insert(0, self.user.get('address', ''))
        
        ctk.CTkButton(right_col, text="LƯU THAY ĐỔI", fg_color="#F39C12", command=self.save_profile_info).pack(pady=30)
        self.new_avatar_path = None

    def load_avatar_preview(self, path):
        if path and os.path.exists(path):
            try:
                img = ctk.CTkImage(Image.open(path), size=(150, 150))
                self.profile_avatar_label.configure(image=img, text="")
            except: self.profile_avatar_label.configure(text="No IMG", image=None)
        else: self.profile_avatar_label.configure(text="👤", font=("Arial", 40), image=None)

    def change_avatar(self):
        path = filedialog.askopenfilename(filetypes=[("Image", "*.jpg *.png *.jpeg")])
        if path: self.new_avatar_path = path; self.load_avatar_preview(path)

    def save_profile_info(self):
        fullname = self.entry_fullname.get().strip()
        phone = self.entry_phone.get().strip()
        address = self.entry_address.get().strip()
        if not fullname: return messagebox.showerror("Lỗi", "Tên không được trống!")
        
        final_avatar = self.user.get('avatar', '')
        if self.new_avatar_path:
            if not os.path.exists("avatars"): os.makedirs("avatars")
            final_avatar = f"avatars/{self.user['username']}_{int(time.time())}.{self.new_avatar_path.split('.')[-1]}"
            try: shutil.copy(self.new_avatar_path, final_avatar)
            except: pass

        users = self.db_users.load_data()
        for u in users:
            if u['username'] == self.user['username']:
                u['fullname'] = fullname; u['phone'] = phone; u['address'] = address; u['avatar'] = final_avatar
                self.user = u; break
        self.db_users.save_data(users)
        self.setup_sidebar()
        messagebox.showinfo("Thành công", "Đã cập nhật thông tin!")

    # ======================== TAB 5: SUPPORT (GIỮ NGUYÊN) ========================
    def setup_support_tab(self):
        self.chat_frame = ctk.CTkFrame(self.tab_support, fg_color="transparent"); self.chat_frame.pack(fill="both", expand=True)
        self.chat_box = ctk.CTkTextbox(self.chat_frame, state="disabled"); self.chat_box.pack(fill="both", expand=True, pady=5)
        
        input_frame = ctk.CTkFrame(self.chat_frame); input_frame.pack(fill="x", pady=5)
        self.chat_entry = ctk.CTkEntry(input_frame, placeholder_text="Nhập tin nhắn..."); self.chat_entry.pack(side="left", fill="x", expand=True, padx=5)
        self.chat_entry.bind("<Return>", self.send_chat)
        ctk.CTkButton(input_frame, text="Gửi", width=60, command=self.send_chat).pack(side="right", padx=5)
        self.load_chat()

    def load_chat(self):
        if self.winfo_exists():
            self.chat_box.configure(state="normal"); self.chat_box.delete("1.0", "end")
            chats = [c for c in self.db_chats.load_data() if c.get('username') == self.user['username'] or c.get('to') == self.user['username']]
            for c in chats: self.chat_box.insert("end", f"[{c.get('time','')}] {'Bạn' if c['sender']=='user' else 'ADMIN'}: {c['msg']}\n")
            self.chat_box.see("end"); self.chat_box.configure(state="disabled"); self.after(3000, self.load_chat)

    def send_chat(self, event=None):
        msg = self.chat_entry.get()
        if msg:
            d = self.db_chats.load_data()
            d.append({"username": self.user['username'], "sender": "user", "msg": msg, "time": time.strftime("%H:%M")})
            self.db_chats.save_data(d); self.chat_entry.delete(0, "end")