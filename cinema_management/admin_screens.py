"""
Admin-related screens
"""
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from screens import BaseScreen
from dialogs import MovieDialog


class AdminDashboard(BaseScreen):
    """Admin dashboard with menu and content area"""
    
    def show(self):
        self.clear_window()
        
        # Top bar
        top_frame = tk.Frame(self.root, height=60)
        top_frame.pack(fill="x")
        
        tk.Label(top_frame, text="🎬 Admin Dashboard", 
                font=("Arial", 20, "bold")).pack(side="left", padx=20, pady=10)
        
        tk.Button(top_frame, text="🌙 Toggle Theme", 
                 command=self.app.toggle_theme).pack(side="right", padx=10)
        tk.Button(top_frame, text="Logout", 
                 command=self.app.show_login_screen).pack(side="right", padx=10)
        
        # Sidebar
        sidebar = tk.Frame(self.root, width=200)
        sidebar.pack(side="left", fill="y", padx=10, pady=10)
        
        tk.Label(sidebar, text="Menu", font=("Arial", 16, "bold")).pack(pady=10)
        
        menu_buttons = [
            ("📊 Dashboard", lambda: AdminDashboardContent(self.root, self.app).show()),
            ("🎬 Manage Movies", lambda: ManageMoviesScreen(self.root, self.app).show()),
            ("📋 View Bookings", lambda: AdminBookingsScreen(self.root, self.app).show()),
            ("👥 Manage Users", lambda: ManageUsersScreen(self.root, self.app).show()),
            ("📈 Reports", lambda: ReportsScreen(self.root, self.app).show())
        ]
        
        for text, command in menu_buttons:
            tk.Button(sidebar, text=text, font=("Arial", 11), 
                     command=command, width=18).pack(pady=5)
        
        # Content area
        self.content_frame = tk.Frame(self.root)
        self.content_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)
        
        self.app.content_frame = self.content_frame
        AdminDashboardContent(self.root, self.app).show()
        self.app.theme_manager.apply_to_widget(self.root)


class AdminDashboardContent:
    """Admin dashboard statistics content"""
    
    def __init__(self, root, app_controller):
        self.root = root
        self.app = app_controller
    
    def show(self):
        content_frame = self.app.content_frame
        for widget in content_frame.winfo_children():
            widget.destroy()
        
        tk.Label(content_frame, text="Dashboard Overview", 
                font=("Arial", 18, "bold")).pack(pady=20)
        
        stats_frame = tk.Frame(content_frame)
        stats_frame.pack(pady=20)
        
        stats_data = self.app.report_service.get_statistics()
        
        stats = [
            ("Total Movies", stats_data['total_movies'], "🎬"),
            ("Total Customers", stats_data['total_customers'], "👥"),
            ("Total Bookings", stats_data['total_bookings'], "🎫"),
            ("Total Revenue", f"${stats_data['total_revenue']:.2f}", "💰")
        ]
        
        for i, (label, value, icon) in enumerate(stats):
            stat_frame = tk.LabelFrame(stats_frame, text=label, font=("Arial", 12, "bold"), 
                                      padx=30, pady=20)
            stat_frame.grid(row=i//2, column=i%2, padx=20, pady=20)
            
            tk.Label(stat_frame, text=icon, font=("Arial", 30)).pack()
            tk.Label(stat_frame, text=str(value), font=("Arial", 20, "bold")).pack()
        
        self.app.theme_manager.apply_to_widget(self.root)


class ManageMoviesScreen:
    """Movie management screen"""
    
    def __init__(self, root, app_controller):
        self.root = root
        self.app = app_controller
    
    def show(self):
        content_frame = self.app.content_frame
        for widget in content_frame.winfo_children():
            widget.destroy()
        
        tk.Label(content_frame, text="Manage Movies", 
                font=("Arial", 18, "bold")).pack(pady=10)
        
        btn_frame = tk.Frame(content_frame)
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="➕ Add New Movie", 
             command=lambda: MovieDialog(self.root, self.app, mode='add', on_success=self.show).show()).pack(side="left", padx=5)
        tk.Button(btn_frame, text="🔄 Refresh", 
                 command=self.show).pack(side="left", padx=5)
        
        list_frame = tk.Frame(content_frame)
        list_frame.pack(fill="both", expand=True, pady=10)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        columns = ("ID", "Title", "Genre", "Duration", "Language", "Rating", "Price")
        tree = ttk.Treeview(list_frame, columns=columns, show="headings", 
                           yscrollcommand=scrollbar.set)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        scrollbar.config(command=tree.yview)
        tree.pack(fill="both", expand=True)
        
        movies = self.app.movie_service.get_all_movies()
        for movie in movies:
            tree.insert("", "end", values=(movie.id, movie.title, movie.genre, 
                                          movie.duration, movie.language, 
                                          movie.rating, movie.price))
        
        action_frame = tk.Frame(content_frame)
        action_frame.pack(pady=10)
        
        def edit_movie():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Please select a movie!")
                return
            movie_id = tree.item(selected[0])['values'][0]
            MovieDialog(self.root, self.app, mode='edit', movie_id=movie_id, on_success=self.show).show()
        
        def delete_movie():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Please select a movie!")
                return
            
            if messagebox.askyesno("Confirm", "Are you sure you want to delete this movie?"):
                movie_id = tree.item(selected[0])['values'][0]
                self.app.movie_service.delete_movie(movie_id)
                messagebox.showinfo("Success", "Movie deleted successfully!")
                self.show()
        
        tk.Button(action_frame, text="✏️ Edit", command=edit_movie).pack(side="left", padx=5)
        tk.Button(action_frame, text="🗑️ Delete", command=delete_movie).pack(side="left", padx=5)
        
        self.app.theme_manager.apply_to_widget(self.root)


class AdminBookingsScreen:
    """View all bookings"""
    
    def __init__(self, root, app_controller):
        self.root = root
        self.app = app_controller
    
    def show(self):
        content_frame = self.app.content_frame
        for widget in content_frame.winfo_children():
            widget.destroy()
        
        tk.Label(content_frame, text="All Bookings", 
                font=("Arial", 18, "bold")).pack(pady=10)
        
        list_frame = tk.Frame(content_frame)
        list_frame.pack(fill="both", expand=True, pady=10)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        columns = ("ID", "User", "Movie", "Seats", "Show Time", "Date", "Price", "Status")
        tree = ttk.Treeview(list_frame, columns=columns, show="headings", 
                           yscrollcommand=scrollbar.set)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        scrollbar.config(command=tree.yview)
        tree.pack(fill="both", expand=True)
        
        bookings = self.app.booking_service.get_booking_details_for_display()
        for row in bookings:
            tree.insert("", "end", values=row)
        
        self.app.theme_manager.apply_to_widget(self.root)


class ManageUsersScreen:
    """User management screen"""
    
    def __init__(self, root, app_controller):
        self.root = root
        self.app = app_controller
    
    def show(self):
        content_frame = self.app.content_frame
        for widget in content_frame.winfo_children():
            widget.destroy()
        
        tk.Label(content_frame, text="Manage Users", 
                font=("Arial", 18, "bold")).pack(pady=10)
        
        list_frame = tk.Frame(content_frame)
        list_frame.pack(fill="both", expand=True, pady=10)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        columns = ("ID", "Username", "Type", "Email", "Phone")
        tree = ttk.Treeview(list_frame, columns=columns, show="headings", 
                           yscrollcommand=scrollbar.set)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        scrollbar.config(command=tree.yview)
        tree.pack(fill="both", expand=True)
        
        users = self.app.user_service.get_all_users()
        for row in users:
            tree.insert("", "end", values=row)
        
        def delete_user():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Please select a user!")
                return
            
            user_id = tree.item(selected[0])['values'][0]
            if user_id == self.app.current_user.id:
                messagebox.showerror("Error", "Cannot delete your own account!")
                return
            
            if messagebox.askyesno("Confirm", "Delete this user?"):
                self.app.user_service.delete_user(user_id)
                messagebox.showinfo("Success", "User deleted!")
                self.show()
        
        tk.Button(content_frame, text="🗑️ Delete User", 
                 command=delete_user).pack(pady=10)
        
        self.app.theme_manager.apply_to_widget(self.root)


class ReportsScreen:
    """Reports and analytics screen"""
    
    def __init__(self, root, app_controller):
        self.root = root
        self.app = app_controller
    
    def show(self):
        content_frame = self.app.content_frame
        for widget in content_frame.winfo_children():
            widget.destroy()
        
        tk.Label(content_frame, text="Reports & Analytics", 
                font=("Arial", 18, "bold")).pack(pady=10)
        
        report_frame = tk.Frame(content_frame)
        report_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Most popular movies
        tk.Label(report_frame, text="Most Popular Movies", 
                font=("Arial", 14, "bold")).pack(pady=10)
        
        popular_movies = self.app.report_service.get_popular_movies()
        
        popular_text = scrolledtext.ScrolledText(report_frame, height=10, width=80)
        popular_text.pack(pady=10)
        
        popular_text.insert("1.0", "Movie\t\t\tBookings\tRevenue\n")
        popular_text.insert("end", "-" * 60 + "\n")
        
        for row in popular_movies:
            title = row[0]
            bookings = row[1] or 0
            revenue = row[2] or 0.0
            popular_text.insert("end", f"{title[:20]}\t\t{bookings}\t\t${revenue:.2f}\n")
        
        popular_text.config(state="disabled")
        
        # Revenue by date
        tk.Label(report_frame, text="Recent Revenue", 
                font=("Arial", 14, "bold")).pack(pady=10)
        
        revenue_data = self.app.report_service.get_revenue_by_date()
        
        revenue_text = scrolledtext.ScrolledText(report_frame, height=10, width=80)
        revenue_text.pack(pady=10)
        
        revenue_text.insert("1.0", "Date\t\t\tRevenue\n")
        revenue_text.insert("end", "-" * 40 + "\n")
        
        for row in revenue_data:
            date = row[0]
            daily = row[1] or 0.0
            revenue_text.insert("end", f"{date}\t\t${daily:.2f}\n")
        
        revenue_text.config(state="disabled")
        
        self.app.theme_manager.apply_to_widget(self.root)