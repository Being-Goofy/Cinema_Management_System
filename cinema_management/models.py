import sqlite3


class DatabaseManager:
    """Handles all database operations"""
    
    def __init__(self, db_name='cinema.db'):
        self.db_name = db_name
        self.conn = None
        self.cursor = None
        self.initialize()
    
    def initialize(self):
        """Initialize database connection and create tables"""
        self.conn = sqlite3.connect(self.db_name)
        self.cursor = self.conn.cursor()
        self._create_tables()
        self._create_default_admin()
    
    def _create_tables(self):
        """Create database tables"""
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                user_type TEXT NOT NULL,
                email TEXT,
                phone TEXT
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS movies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                genre TEXT,
                duration INTEGER,
                language TEXT,
                rating TEXT,
                price REAL,
                show_times TEXT,
                description TEXT
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                movie_id INTEGER,
                seats TEXT,
                show_time TEXT,
                booking_date TEXT,
                total_price REAL,
                status TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (movie_id) REFERENCES movies(id)
            )
        ''')
        
        self.conn.commit()
    
    def _create_default_admin(self):
        """Create default admin account"""
        self.cursor.execute("SELECT * FROM users WHERE username='admin'")
        if not self.cursor.fetchone():
            self.cursor.execute(
                "INSERT INTO users (username, password, user_type, email) VALUES (?, ?, ?, ?)",
                ('admin', 'admin123', 'admin', 'admin@cinema.com')
            )
            self.conn.commit()
    
    def execute(self, query, params=()):
        """Execute a query and return cursor"""
        self.cursor.execute(query, params)
        return self.cursor
    
    def commit(self):
        """Commit changes"""
        self.conn.commit()
    
    def fetchone(self):
        """Fetch one result"""
        return self.cursor.fetchone()
    
    def fetchall(self):
        """Fetch all results"""
        return self.cursor.fetchall()
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()


class User:
    """User model"""
    
    def __init__(self, user_id, username, password, user_type, email, phone):
        self.id = user_id
        self.username = username
        self.password = password
        self.user_type = user_type
        self.email = email
        self.phone = phone
    
    @staticmethod
    def from_tuple(user_tuple):
        """Create User object from database tuple"""
        if user_tuple:
            return User(*user_tuple)
        return None
    
    def is_admin(self):
        """Check if user is admin"""
        return self.user_type == 'admin'


class Movie:
    """Movie model"""
    
    def __init__(self, movie_id, title, genre, duration, language, rating, price, show_times, description):
        self.id = movie_id
        self.title = title
        self.genre = genre
        self.duration = duration
        self.language = language
        self.rating = rating
        self.price = price
        self.show_times = show_times
        self.description = description
    
    @staticmethod
    def from_tuple(movie_tuple):
        """Create Movie object from database tuple"""
        if movie_tuple:
            return Movie(*movie_tuple)
        return None
    
    def get_show_times_list(self):
        """Get show times as list"""
        return [t.strip() for t in self.show_times.split(',')] if self.show_times else []


class Booking:
    """Booking model"""
    
    def __init__(self, booking_id, user_id, movie_id, seats, show_time, booking_date, total_price, status):
        self.id = booking_id
        self.user_id = user_id
        self.movie_id = movie_id
        self.seats = seats
        self.show_time = show_time
        self.booking_date = booking_date
        self.total_price = total_price
        self.status = status
    
    @staticmethod
    def from_tuple(booking_tuple):
        """Create Booking object from database tuple"""
        if booking_tuple:
            return Booking(*booking_tuple)
        return None
    
    def get_seats_list(self):
        """Get seats as list"""
        return self.seats.split(',') if self.seats else []
# End of models.py
