"""
Business logic services
"""
import sqlite3
from datetime import datetime
from models import User, Movie, Booking


class AuthService:
    """Handles authentication operations"""
    
    def __init__(self, db_manager):
        self.db = db_manager
    
    def login(self, username, password):
        """Authenticate user"""
        self.db.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )
        user_tuple = self.db.fetchone()
        return User.from_tuple(user_tuple)
    
    def register(self, username, password, email, phone):
        """Register new user"""
        try:
            self.db.execute(
                "INSERT INTO users (username, password, user_type, email, phone) VALUES (?, ?, ?, ?, ?)",
                (username, password, 'customer', email, phone)
            )
            self.db.commit()
            return True, "Registration successful!"
        except sqlite3.IntegrityError:
            return False, "Username already exists!"
    
    def get_user_by_id(self, user_id):
        """Get user by ID"""
        self.db.execute("SELECT * FROM users WHERE id=?", (user_id,))
        return User.from_tuple(self.db.fetchone())


class MovieService:
    """Handles movie operations"""
    
    def __init__(self, db_manager):
        self.db = db_manager
    
    def get_all_movies(self):
        """Get all movies"""
        self.db.execute("SELECT * FROM movies")
        return [Movie.from_tuple(row) for row in self.db.fetchall()]
    
    def search_movies(self, search_term):
        """Search movies by title or genre"""
        self.db.execute(
            "SELECT * FROM movies WHERE title LIKE ? OR genre LIKE ?",
            (f"%{search_term}%", f"%{search_term}%")
        )
        return [Movie.from_tuple(row) for row in self.db.fetchall()]
    
    def get_movie_by_id(self, movie_id):
        """Get movie by ID"""
        self.db.execute("SELECT * FROM movies WHERE id=?", (movie_id,))
        return Movie.from_tuple(self.db.fetchone())
    
    def add_movie(self, title, genre, duration, language, rating, price, show_times, description):
        """Add new movie"""
        self.db.execute(
            """INSERT INTO movies (title, genre, duration, language, rating, price, show_times, description)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (title, genre, duration, language, rating, price, show_times, description)
        )
        self.db.commit()
    
    def update_movie(self, movie_id, title, genre, duration, language, rating, price, show_times, description):
        """Update existing movie"""
        self.db.execute(
            """UPDATE movies SET title=?, genre=?, duration=?, language=?, 
               rating=?, price=?, show_times=?, description=? WHERE id=?""",
            (title, genre, duration, language, rating, price, show_times, description, movie_id)
        )
        self.db.commit()
    
    def delete_movie(self, movie_id):
        """Delete movie"""
        self.db.execute("DELETE FROM movies WHERE id=?", (movie_id,))
        self.db.commit()


class BookingService:
    """Handles booking operations"""
    
    def __init__(self, db_manager):
        self.db = db_manager
    
    def create_booking(self, user_id, movie_id, seats, show_time, total_price):
        """Create new booking"""
        booking_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.db.execute(
            """INSERT INTO bookings (user_id, movie_id, seats, show_time, 
               booking_date, total_price, status)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (user_id, movie_id, seats, show_time, booking_date, total_price, 'confirmed')
        )
        self.db.commit()
    
    def get_user_bookings(self, user_id):
        """Get all bookings for a user"""
        self.db.execute("""
            SELECT b.id, b.user_id, b.movie_id, b.seats, b.show_time, 
                   b.booking_date, b.total_price, b.status
            FROM bookings b
            WHERE b.user_id = ?
            ORDER BY b.booking_date DESC
        """, (user_id,))
        return [Booking.from_tuple(row) for row in self.db.fetchall()]
    
    def get_all_bookings(self):
        """Get all bookings"""
        self.db.execute("""
            SELECT b.id, b.user_id, b.movie_id, b.seats, b.show_time, 
                   b.booking_date, b.total_price, b.status
            FROM bookings b
            ORDER BY b.booking_date DESC
        """)
        return [Booking.from_tuple(row) for row in self.db.fetchall()]
    
    def cancel_booking(self, booking_id):
        """Cancel a booking"""
        self.db.execute("UPDATE bookings SET status='cancelled' WHERE id=?", (booking_id,))
        self.db.commit()
    
    def get_booking_details_for_display(self):
        """Get booking details with user and movie names"""
        self.db.execute("""
            SELECT b.id, u.username, m.title, b.seats, b.show_time, 
                   b.booking_date, b.total_price, b.status
            FROM bookings b
            JOIN users u ON b.user_id = u.id
            JOIN movies m ON b.movie_id = m.id
            ORDER BY b.booking_date DESC
        """)
        return self.db.fetchall()


class ReportService:
    """Handles reporting and analytics"""
    
    def __init__(self, db_manager):
        self.db = db_manager
    
    def get_statistics(self):
        """Get dashboard statistics"""
        stats = {}
        
        self.db.execute("SELECT COUNT(*) FROM movies")
        stats['total_movies'] = self.db.fetchone()[0]
        
        self.db.execute("SELECT COUNT(*) FROM users WHERE user_type='customer'")
        stats['total_customers'] = self.db.fetchone()[0]
        
        self.db.execute("SELECT COUNT(*) FROM bookings WHERE status='confirmed'")
        stats['total_bookings'] = self.db.fetchone()[0]
        
        self.db.execute("SELECT SUM(total_price) FROM bookings WHERE status='confirmed'")
        stats['total_revenue'] = self.db.fetchone()[0] or 0.0
        
        return stats
    
    def get_popular_movies(self, limit=5):
        """Get most popular movies"""
        self.db.execute("""
            SELECT m.title, COUNT(b.id) as bookings, SUM(b.total_price) as revenue
            FROM movies m
            LEFT JOIN bookings b ON m.id = b.movie_id
            WHERE b.status = 'confirmed'
            GROUP BY m.id
            ORDER BY bookings DESC
            LIMIT ?
        """, (limit,))
        return self.db.fetchall()
    
    def get_revenue_by_date(self, limit=10):
        """Get revenue by date"""
        self.db.execute("""
            SELECT booking_date, SUM(total_price) as daily_revenue
            FROM bookings
            WHERE status = 'confirmed'
            GROUP BY booking_date
            ORDER BY booking_date DESC
            LIMIT ?
        """, (limit,))
        return self.db.fetchall()
    
    def get_user_statistics(self, user_id):
        """Get statistics for a specific user"""
        stats = {}
        
        self.db.execute(
            "SELECT COUNT(*) FROM bookings WHERE user_id=? AND status='confirmed'",
            (user_id,)
        )
        stats['total_bookings'] = self.db.fetchone()[0]
        
        self.db.execute(
            "SELECT SUM(total_price) FROM bookings WHERE user_id=? AND status='confirmed'",
            (user_id,)
        )
        stats['total_spent'] = self.db.fetchone()[0] or 0.0
        
        return stats


class UserService:
    """Handles user management operations"""
    
    def __init__(self, db_manager):
        self.db = db_manager
    
    def get_all_users(self):
        """Get all users"""
        self.db.execute("SELECT id, username, user_type, email, phone FROM users")
        return self.db.fetchall()
    
    def delete_user(self, user_id):
        """Delete a user"""
        self.db.execute("DELETE FROM users WHERE id=?", (user_id,))
        self.db.commit()