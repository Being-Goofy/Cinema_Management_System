"""
Customer-related screens
"""
import tkinter as tk
from tkinter import ttk, messagebox
from screens import BaseScreen
from dialogs import BookingDialog


class CustomerDashboard(BaseScreen):
    """Customer dashboard"""
    
    def show(self):
        self.clear_window()
        
        # Top bar
        top_frame = tk.Frame(self.root, height=60)
        top_frame.pack(fill="x")
        
        tk.Label(top_frame, text="🎬 Cinema Booking System", 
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
            ("🎬 Browse Movies", lambda: BrowseMoviesScreen(self.root, self.app).show()),
            ("🎫 My Bookings", lambda: MyBookingsScreen(self.root, self.app).show()),
            ("👤 My Profile", lambda: ProfileScreen(self.root, self.app).show())
        ]
        
        for text, command in menu_buttons:
            tk.Button(sidebar, text=text, font=("Arial", 11), 
                     command=command, width=18).pack(pady=5)
        
        # Content area
        self.content_frame = tk.Frame(self.root)
        self.content_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)
        
        self.app.content_frame = self.content_frame
        BrowseMoviesScreen(self.root, self.app).show()
        self.app.theme_manager.apply_to_widget(self.root)


class BrowseMoviesScreen:
    """Browse and search movies"""
    
    def __init__(self, root, app_controller):
        self.root = root
        self.app = app_controller
        self.movies_display_frame = None
    
    def show(self):
        content_frame = self.app.content_frame
        for widget in content_frame.winfo_children():
            widget.destroy()
        
        tk.Label(content_frame, text="Browse Movies", 
                font=("Arial", 18, "bold")).pack(pady=10)
        
        # Search frame
        search_frame = tk.Frame(content_frame)
        search_frame.pack(pady=10)
        
        tk.Label(search_frame, text="Search:", font=("Arial", 11)).pack(side="left", padx=5)
        search_entry = tk.Entry(search_frame, font=("Arial", 11), width=30)
        search_entry.pack(side="left", padx=5)
        
        def search_movies():
            search_term = search_entry.get()
            self.display_movies(search_term)
        
        tk.Button(search_frame, text="🔍 Search", 
                 command=search_movies).pack(side="left", padx=5)
        tk.Button(search_frame, text="🔄 Show All", 
                 command=lambda: self.display_movies("")).pack(side="left", padx=5)
        
        # Movies display area
        self.movies_display_frame = tk.Frame(content_frame)
        self.movies_display_frame.pack(fill="both", expand=True, pady=10)
        
        self.display_movies("")
        self.app.theme_manager.apply_to_widget(self.root)
    
    def display_movies(self, search_term=""):
        """Display movies in grid"""
        for widget in self.movies_display_frame.winfo_children():
            widget.destroy()
        
        # Create canvas with scrollbar
        canvas = tk.Canvas(self.movies_display_frame)
        scrollbar = tk.Scrollbar(self.movies_display_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Get movies
        if search_term:
            movies = self.app.movie_service.search_movies(search_term)
        else:
            movies = self.app.movie_service.get_all_movies()
        
        if not movies:
            tk.Label(scrollable_frame, text="No movies found!", 
                    font=("Arial", 14)).pack(pady=50)
        else:
            row = 0
            col = 0
            for movie in movies:
                movie_frame = tk.LabelFrame(scrollable_frame, text=movie.title, 
                                           font=("Arial", 12, "bold"), padx=15, pady=10)
                movie_frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
                
                info = f"Genre: {movie.genre}\n"
                info += f"Duration: {movie.duration} min\n"
                info += f"Language: {movie.language}\n"
                info += f"Rating: {movie.rating}\n"
                info += f"Price: ${movie.price}\n"
                
                tk.Label(movie_frame, text=info, font=("Arial", 10), 
                        justify="left").pack(pady=5)
                
                tk.Button(movie_frame, text="📖 View Details & Book", 
                         command=lambda m=movie: BookingDialog(self.root, self.app, m).show()).pack(pady=5)
                
                col += 1
                if col > 2:
                    col = 0
                    row += 1
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.app.theme_manager.apply_to_widget(self.root)


class MyBookingsScreen:
    """View user's bookings"""
    
    def __init__(self, root, app_controller):
        self.root = root
        self.app = app_controller
    
    def show(self):
        content_frame = self.app.content_frame
        for widget in content_frame.winfo_children():
            widget.destroy()
        
        tk.Label(content_frame, text="My Bookings", 
                font=("Arial", 18, "bold")).pack(pady=10)
        
        list_frame = tk.Frame(content_frame)
        list_frame.pack(fill="both", expand=True, pady=10)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        columns = ("ID", "Movie", "Seats", "Show Time", "Date", "Price", "Status")
        tree = ttk.Treeview(list_frame, columns=columns, show="headings", 
                           yscrollcommand=scrollbar.set)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        scrollbar.config(command=tree.yview)
        tree.pack(fill="both", expand=True)
        
        bookings = self.app.booking_service.get_user_bookings(self.app.current_user.id)
        
        for booking in bookings:
            movie = self.app.movie_service.get_movie_by_id(booking.movie_id)
            tree.insert("", "end", values=(
                booking.id, 
                movie.title if movie else "Unknown", 
                booking.seats, 
                booking.show_time, 
                booking.booking_date, 
                f"${booking.total_price:.2f}", 
                booking.status
            ))
        
        def cancel_booking():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Please select a booking!")
                return
            
            booking_id = tree.item(selected[0])['values'][0]
            status = tree.item(selected[0])['values'][6]
            
            if status == 'cancelled':
                messagebox.showinfo("Info", "This booking is already cancelled!")
                return
            
            if messagebox.askyesno("Confirm", "Cancel this booking?"):
                self.app.booking_service.cancel_booking(booking_id)
                messagebox.showinfo("Success", "Booking cancelled!")
                self.show()
        
        tk.Button(content_frame, text="❌ Cancel Booking", 
                 command=cancel_booking, font=("Arial", 11)).pack(pady=10)
        
        self.app.theme_manager.apply_to_widget(self.root)


class ProfileScreen:
    """User profile screen"""
    
    def __init__(self, root, app_controller):
        self.root = root
        self.app = app_controller
    
    def show(self):
        content_frame = self.app.content_frame
        for widget in content_frame.winfo_children():
            widget.destroy()
        
        tk.Label(content_frame, text="My Profile", 
                font=("Arial", 18, "bold")).pack(pady=20)
        
        user = self.app.current_user
        
        profile_frame = tk.LabelFrame(content_frame, text="Profile Information", 
                                     font=("Arial", 14), padx=40, pady=30)
        profile_frame.pack(pady=20)
        
        info = f"Username: {user.username}\n\n"
        info += f"User Type: {user.user_type.capitalize()}\n\n"
        info += f"Email: {user.email or 'Not provided'}\n\n"
        info += f"Phone: {user.phone or 'Not provided'}\n\n"
        
        # Get booking statistics
        stats = self.app.report_service.get_user_statistics(user.id)
        
        info += f"Total Bookings: {stats['total_bookings']}\n\n"
        info += f"Total Spent: ${stats['total_spent']:.2f}"
        
        tk.Label(profile_frame, text=info, font=("Arial", 12), 
                justify="left").pack()
        
        self.app.theme_manager.apply_to_widget(self.root)