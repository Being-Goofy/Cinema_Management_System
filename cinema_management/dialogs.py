"""
Dialog windows for movie management and booking
"""
import tkinter as tk
from tkinter import messagebox
from datetime import datetime


class MovieDialog:
    """Dialog for adding/editing movies"""
    
    def __init__(self, root, app_controller, mode='add', movie_id=None, on_success=None):
        self.root = root
        self.app = app_controller
        self.mode = mode
        self.movie_id = movie_id
        self.on_success = on_success
        self.dialog = None
    
    def show(self):
        self.dialog = tk.Toplevel(self.root)
        self.dialog.title("Add New Movie" if self.mode == 'add' else "Edit Movie")
        self.dialog.geometry("500x600")
        self.dialog.resizable(False, False)
        
        movie = None
        if self.mode == 'edit' and self.movie_id:
            movie = self.app.movie_service.get_movie_by_id(self.movie_id)
        
        tk.Label(self.dialog, text="Add New Movie" if self.mode == 'add' else "Edit Movie", 
                font=("Arial", 16, "bold")).pack(pady=10)
        
        form_frame = tk.Frame(self.dialog)
        form_frame.pack(pady=10, padx=20)
        
        fields = [
            ("Title:", "title", movie.title if movie else ""),
            ("Genre:", "genre", movie.genre if movie else ""),
            ("Duration (min):", "duration", movie.duration if movie else ""),
            ("Language:", "language", movie.language if movie else ""),
            ("Rating:", "rating", movie.rating if movie else ""),
            ("Price ($):", "price", movie.price if movie else ""),
            ("Show Times (comma separated):", "show_times", movie.show_times if movie else "")
        ]
        
        entries = {}
        for i, (label, key, value) in enumerate(fields):
            tk.Label(form_frame, text=label, font=("Arial", 10)).grid(row=i, column=0, 
                                                                       sticky="w", pady=8)
            entry = tk.Entry(form_frame, font=("Arial", 10), width=30)
            if value:
                entry.insert(0, str(value))
            entry.grid(row=i, column=1, pady=8, padx=10)
            entries[key] = entry
        
        tk.Label(form_frame, text="Description:", font=("Arial", 10)).grid(row=len(fields), 
                                                                           column=0, sticky="nw", pady=8)
        desc_text = tk.Text(form_frame, font=("Arial", 10), width=30, height=5)
        if movie and movie.description:
            desc_text.insert("1.0", movie.description)
        desc_text.grid(row=len(fields), column=1, pady=8, padx=10)
        
        def save_movie():
            try:
                title = entries['title'].get()
                genre = entries['genre'].get()
                duration = int(entries['duration'].get())
                language = entries['language'].get()
                rating = entries['rating'].get()
                price = float(entries['price'].get())
                show_times = entries['show_times'].get()
                description = desc_text.get("1.0", "end-1c")
                
                if not all([title, genre, duration, language, rating, price, show_times]):
                    messagebox.showerror("Error", "Please fill all fields!")
                    return
                
                if self.mode == 'add':
                    self.app.movie_service.add_movie(title, genre, duration, language, 
                                                    rating, price, show_times, description)
                    messagebox.showinfo("Success", "Movie added successfully!")
                else:
                    self.app.movie_service.update_movie(self.movie_id, title, genre, duration, 
                                                       language, rating, price, show_times, description)
                    messagebox.showinfo("Success", "Movie updated successfully!")
                
                self.dialog.destroy()
                if self.on_success:
                    self.on_success()
                    
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numbers for duration and price!")
        
        tk.Button(self.dialog, text="Save Movie", command=save_movie, 
                 font=("Arial", 11)).pack(pady=10)
        
        self.app.theme_manager.apply_to_widget(self.dialog)


class BookingDialog:
    """Dialog for booking movie tickets"""
    
    def __init__(self, root, app_controller, movie):
        self.root = root
        self.app = app_controller
        self.movie = movie
        self.dialog = None
        self.selected_seats = []
        self.seat_buttons = {}
        self.total_label = None
        self.selected_time = None
    
    def show(self):
        self.dialog = tk.Toplevel(self.root)
        self.dialog.title(f"Book: {self.movie.title}")
        self.dialog.geometry("700x650")
        
        # Movie details
        details_frame = tk.LabelFrame(self.dialog, text="Movie Details", 
                                     font=("Arial", 14, "bold"), padx=20, pady=15)
        details_frame.pack(fill="x", padx=20, pady=10)
        
        info = f"Title: {self.movie.title}\n"
        info += f"Genre: {self.movie.genre}\n"
        info += f"Duration: {self.movie.duration} minutes\n"
        info += f"Language: {self.movie.language}\n"
        info += f"Rating: {self.movie.rating}\n"
        info += f"Price per seat: ${self.movie.price}\n\n"
        info += f"Description:\n{self.movie.description or 'No description available'}"
        
        tk.Label(details_frame, text=info, font=("Arial", 11), 
                justify="left").pack(anchor="w")
        
        # Show time selection
        time_frame = tk.LabelFrame(self.dialog, text="Select Show Time", 
                                  font=("Arial", 12, "bold"), padx=20, pady=10)
        time_frame.pack(fill="x", padx=20, pady=10)
        
        show_times = self.movie.get_show_times_list()
        self.selected_time = tk.StringVar(value=show_times[0] if show_times else "")
        
        for time in show_times:
            tk.Radiobutton(time_frame, text=time, variable=self.selected_time, 
                          value=time, font=("Arial", 10)).pack(anchor="w")
        
        # Seat selection
        seat_frame = tk.LabelFrame(self.dialog, text="Select Seats", 
                                  font=("Arial", 12, "bold"), padx=20, pady=10)
        seat_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        tk.Label(seat_frame, text="🎬 SCREEN 🎬", font=("Arial", 14, "bold")).pack(pady=10)
        
        # Create seat grid
        seats_grid = tk.Frame(seat_frame)
        seats_grid.pack()
        
        rows = ['A', 'B', 'C', 'D', 'E', 'F']
        cols = range(1, 11)
        
        for i, row in enumerate(rows):
            row_frame = tk.Frame(seats_grid)
            row_frame.pack()
            
            tk.Label(row_frame, text=row, font=("Arial", 10, "bold"), 
                    width=2).pack(side="left")
            
            for col in cols:
                seat_id = f"{row}{col}"
                btn = tk.Button(row_frame, text="💺", width=3, bg="lightgreen",
                               command=lambda s=seat_id: self.toggle_seat(s))
                btn.pack(side="left", padx=2, pady=2)
                self.seat_buttons[seat_id] = btn
        
        # Legend
        legend_frame = tk.Frame(seat_frame)
        legend_frame.pack(pady=10)
        
        tk.Label(legend_frame, text="💺 Available", bg="lightgreen", 
                width=12).pack(side="left", padx=5)
        tk.Label(legend_frame, text="💺 Selected", bg="orange", 
                width=12).pack(side="left", padx=5)
        
        # Total and book button
        bottom_frame = tk.Frame(self.dialog)
        bottom_frame.pack(fill="x", padx=20, pady=10)
        
        self.total_label = tk.Label(bottom_frame, text="Total: $0.00", 
                                    font=("Arial", 14, "bold"))
        self.total_label.pack(side="left")
        
        tk.Button(bottom_frame, text="🎫 Confirm Booking", 
                 command=self.book_seats, font=("Arial", 12)).pack(side="right")
        
        self.app.theme_manager.apply_to_widget(self.dialog)
    
    def toggle_seat(self, seat_id):
        """Toggle seat selection"""
        if seat_id in self.selected_seats:
            self.selected_seats.remove(seat_id)
            self.seat_buttons[seat_id].config(bg="lightgreen")
        else:
            if len(self.selected_seats) < 10:
                self.selected_seats.append(seat_id)
                self.seat_buttons[seat_id].config(bg="orange")
            else:
                messagebox.showwarning("Limit", "Maximum 10 seats per booking!")
        
        self.update_total()
    
    def update_total(self):
        """Update total price"""
        total = len(self.selected_seats) * self.movie.price
        self.total_label.config(text=f"Total: ${total:.2f}")
    
    def book_seats(self):
        """Confirm booking"""
        if not self.selected_seats:
            messagebox.showwarning("Warning", "Please select at least one seat!")
            return
        
        if not self.selected_time.get():
            messagebox.showwarning("Warning", "Please select a show time!")
            return
        
        total_price = len(self.selected_seats) * self.movie.price
        seats_str = ",".join(self.selected_seats)
        
        self.app.booking_service.create_booking(
            self.app.current_user.id,
            self.movie.id,
            seats_str,
            self.selected_time.get(),
            total_price
        )
        
        messagebox.showinfo("Success", 
                          f"Booking confirmed!\nSeats: {seats_str}\nTotal: ${total_price:.2f}")
        self.dialog.destroy()