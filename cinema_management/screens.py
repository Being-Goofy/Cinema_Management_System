"""
Base screen class and common screens (Login, Register)
"""
import tkinter as tk
from tkinter import messagebox
from abc import ABC, abstractmethod


class BaseScreen(ABC):
    """Abstract base class for all screens"""
    
    def __init__(self, root, app_controller):
        self.root = root
        self.app = app_controller
    
    @abstractmethod
    def show(self):
        """Display the screen"""
        pass
    
    def clear_window(self):
        """Clear all widgets from window"""
        for widget in self.root.winfo_children():
            widget.destroy()


class LoginScreen(BaseScreen):
    """Login screen"""
    
    def show(self):
        self.clear_window()
        
        main_frame = tk.Frame(self.root)
        main_frame.pack(expand=True)
        
        title_label = tk.Label(main_frame, text="🎬 Cinema Management System", 
                              font=("Arial", 28, "bold"))
        title_label.pack(pady=30)
        
        login_frame = tk.LabelFrame(main_frame, text="Login", 
                                   font=("Arial", 16), padx=40, pady=30)
        login_frame.pack(pady=20)
        
        tk.Label(login_frame, text="Username:", font=("Arial", 12)).grid(row=0, column=0, 
                                                                         sticky="w", pady=10)
        username_entry = tk.Entry(login_frame, font=("Arial", 12), width=25)
        username_entry.grid(row=0, column=1, pady=10, padx=10)
        
        tk.Label(login_frame, text="Password:", font=("Arial", 12)).grid(row=1, column=0, 
                                                                         sticky="w", pady=10)
        password_entry = tk.Entry(login_frame, font=("Arial", 12), width=25, show="*")
        password_entry.grid(row=1, column=1, pady=10, padx=10)
        
        button_frame = tk.Frame(login_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=20)
        
        def login():
            username = username_entry.get()
            password = password_entry.get()
            
            if not username or not password:
                messagebox.showerror("Error", "Please fill all fields!")
                return
            
            user = self.app.auth_service.login(username, password)
            
            if user:
                self.app.set_current_user(user)
                messagebox.showinfo("Success", f"Welcome {username}!")
                
                if user.is_admin():
                    self.app.show_admin_dashboard()
                else:
                    self.app.show_customer_dashboard()
            else:
                messagebox.showerror("Error", "Invalid credentials!")
        
        tk.Button(button_frame, text="Login", font=("Arial", 12), 
                 command=login, width=10).pack(side="left", padx=5)
        tk.Button(button_frame, text="Register", font=("Arial", 12), 
                 command=self.app.show_register_screen, width=10).pack(side="left", padx=5)
        
        theme_btn = tk.Button(main_frame, text="🌙 Dark Mode", 
                             command=self.toggle_theme_with_button, name="theme_toggle")
        theme_btn.pack(pady=10)
        
        self.app.theme_manager.apply_to_widget(self.root)
    
    def toggle_theme_with_button(self):
        """Toggle theme and update button text"""
        self.app.toggle_theme()
        for widget in self.root.winfo_children():
            if isinstance(widget, tk.Frame):
                for child in widget.winfo_children():
                    if isinstance(child, tk.Button) and 'theme_toggle' in str(child):
                        child.config(text="☀️ Light Mode" if self.app.theme_manager.current_theme == 'dark' 
                                    else "🌙 Dark Mode")


class RegisterScreen(BaseScreen):
    """Registration screen"""
    
    def show(self):
        self.clear_window()
        
        main_frame = tk.Frame(self.root)
        main_frame.pack(expand=True)
        
        title_label = tk.Label(main_frame, text="Register New Account", 
                              font=("Arial", 24, "bold"))
        title_label.pack(pady=20)
        
        register_frame = tk.LabelFrame(main_frame, text="Registration Form", 
                                      font=("Arial", 14), padx=40, pady=20)
        register_frame.pack(pady=20)
        
        fields = [
            ("Username:", "username"),
            ("Password:", "password"),
            ("Confirm Password:", "confirm_password"),
            ("Email:", "email"),
            ("Phone:", "phone")
        ]
        
        entries = {}
        for i, (label, key) in enumerate(fields):
            tk.Label(register_frame, text=label, font=("Arial", 11)).grid(row=i, column=0, 
                                                                          sticky="w", pady=8)
            entry = tk.Entry(register_frame, font=("Arial", 11), width=30)
            if "password" in key.lower():
                entry.config(show="*")
            entry.grid(row=i, column=1, pady=8, padx=10)
            entries[key] = entry
        
        def register():
            username = entries['username'].get()
            password = entries['password'].get()
            confirm_password = entries['confirm_password'].get()
            email = entries['email'].get()
            phone = entries['phone'].get()
            
            if not all([username, password, confirm_password, email]):
                messagebox.showerror("Error", "Please fill all required fields!")
                return
            
            if password != confirm_password:
                messagebox.showerror("Error", "Passwords do not match!")
                return
            
            if len(password) < 6:
                messagebox.showerror("Error", "Password must be at least 6 characters!")
                return
            
            success, message = self.app.auth_service.register(username, password, email, phone)
            
            if success:
                messagebox.showinfo("Success", message + " Please login.")
                self.app.show_login_screen()
            else:
                messagebox.showerror("Error", message)
        
        button_frame = tk.Frame(register_frame)
        button_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        
        tk.Button(button_frame, text="Register", font=("Arial", 12), 
                 command=register, width=12).pack(side="left", padx=5)
        tk.Button(button_frame, text="Back to Login", font=("Arial", 12), 
                 command=self.app.show_login_screen, width=12).pack(side="left", padx=5)
        
        self.app.theme_manager.apply_to_widget(self.root)