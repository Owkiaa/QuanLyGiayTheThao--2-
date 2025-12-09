import customtkinter as ctk
from tkinter import messagebox
import time
from data_manager import DataManager
from admin_view import AdminView
from customer_view import CustomerView

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

ADMIN_SECRET_KEY = "123"  # Mã bí mật để tạo tài khoản Admin

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("HỆ THỐNG CỬA HÀNG GIÀY")
        self.geometry("900x600")
        
        self.user_db = DataManager('users.json')
        self.current_role_mode = None 
        
        self.container = ctk.CTkFrame(self)
        self.container.pack(fill="both", expand=True)
        
        self.show_role_selection()

    def clear_frame(self):
        for widget in self.container.winfo_children(): widget.destroy()

    def show_role_selection(self):
        self.clear_frame()
        frame = ctk.CTkFrame(self.container, width=500, height=400, fg_color="transparent")
        frame.place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(frame, text="SHOP GIÀY STORE", font=("Arial", 30, "bold")).pack(pady=40)
        
        ctk.CTkButton(frame, text="QUẢN TRỊ VIÊN", width=300, height=50, fg_color="#E74C3C", 
                      command=lambda: self.show_login("admin")).pack(pady=10)
        ctk.CTkButton(frame, text="KHÁCH HÀNG", width=300, height=50, fg_color="#3498DB", 
                      command=lambda: self.show_login("user")).pack(pady=10)

    def show_login(self, role):
        self.current_role_mode = role
        self.clear_frame()
        frame = ctk.CTkFrame(self.container, width=350, height=500)
        frame.place(relx=0.5, rely=0.5, anchor="center")
        
        title = "LOGIN ADMIN" if role == "admin" else "LOGIN USER"
        ctk.CTkLabel(frame, text=title, font=("Arial", 22, "bold")).pack(pady=20)
        
        self.e_user = ctk.CTkEntry(frame, width=250, placeholder_text="Username"); self.e_user.pack(pady=10)
        self.e_pass = ctk.CTkEntry(frame, width=250, placeholder_text="Password", show="*"); self.e_pass.pack(pady=10)
        
        ctk.CTkButton(frame, text="Đăng nhập", command=self.handle_login).pack(pady=20)
        
        ctk.CTkButton(frame, text="Chưa có nick? Đăng ký ngay", fg_color="transparent", text_color="gray",
                      command=lambda: self.show_register(role)).pack()
        ctk.CTkButton(frame, text="<< Quay lại", fg_color="transparent", text_color="gray",
                      command=self.show_role_selection).pack(pady=10)

    def show_register(self, role):
        self.clear_frame()
        frame = ctk.CTkFrame(self.container, width=350, height=500)
        frame.place(relx=0.5, rely=0.5, anchor="center")
        
        ctk.CTkLabel(frame, text=f"ĐĂNG KÝ {role.upper()}", font=("Arial", 20, "bold")).pack(pady=20)
        
        self.reg_name = ctk.CTkEntry(frame, width=250, placeholder_text="Họ tên"); self.reg_name.pack(pady=5)
        self.reg_user = ctk.CTkEntry(frame, width=250, placeholder_text="Username"); self.reg_user.pack(pady=5)
        self.reg_pass = ctk.CTkEntry(frame, width=250, placeholder_text="Password", show="*"); self.reg_pass.pack(pady=5)
        
        self.reg_key = None
        if role == "admin":
            self.reg_key = ctk.CTkEntry(frame, width=250, placeholder_text="Mã bí mật (gõ '123')")
            self.reg_key.pack(pady=5)

        ctk.CTkButton(frame, text="Đăng ký", fg_color="green", command=lambda: self.handle_register(role)).pack(pady=20)
        ctk.CTkButton(frame, text="Hủy", fg_color="transparent", text_color="gray", command=lambda: self.show_login(role)).pack()

    def handle_login(self):
        u, p = self.e_user.get(), self.e_pass.get()
        users = self.user_db.load_data()
        found = next((x for x in users if x['username'] == u and x['password'] == p), None)
        
        if found and found['role'] == self.current_role_mode:
            if self.current_role_mode == 'admin': 
                self.clear_frame()
                AdminView(self.container, self).pack(fill="both", expand=True)
            else: 
                self.clear_frame()
                CustomerView(self.container, self, found).pack(fill="both", expand=True)
        else:
            messagebox.showerror("Lỗi", "Sai tài khoản, mật khẩu hoặc sai cổng đăng nhập!")

    def handle_register(self, role):
        name, user, pwd = self.reg_name.get(), self.reg_user.get(), self.reg_pass.get()
        if not name or not user or not pwd: return messagebox.showwarning("Lỗi", "Nhập đủ đi bạn!")
        
        if role == "admin" and self.reg_key.get() != ADMIN_SECRET_KEY:
            return messagebox.showerror("Lỗi", "Sai mã bí mật cửa hàng!")

        users = self.user_db.load_data()
        if any(u['username'] == user for u in users): return messagebox.showerror("Lỗi", "Tên này có người dùng rồi!")
        
        new_u = {"id": f"u{int(time.time())}", "username": user, "password": pwd, "fullname": name, "role": role}
        users.append(new_u)
        self.user_db.save_data(users)
        messagebox.showinfo("OK", "Đăng ký thành công! Mời đăng nhập.")
        self.show_login(role)

if __name__ == "__main__":
    app = App()
    app.mainloop()