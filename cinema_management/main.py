"""
Cinema Management System - Main Application Controller
Refactored with proper OOP design
"""
import tkinter as tk
from models import DatabaseManager
from services import AuthService, MovieService, BookingService, ReportService, UserService
from theme_manager import ThemeManager
from screens import LoginScreen, RegisterScreen
from admin_screens import AdminDashboard
from customer_screens import CustomerDashboard


class CinemaApp:
    """Main application controller"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Cinema Management System")
        self.root.geometry("1200x700")
        self.root.resizable(False, False)
        
        # Initialize components
        self.db_manager = DatabaseManager()
        self.theme_manager = ThemeManager()
        
        # Initialize services
        self.auth_service = AuthService(self.db_manager)
        self.movie_service = MovieService(self.db_manager)
        self.booking_service = BookingService(self.db_manager)
        self.report_service = ReportService(self.db_manager)
        self.user_service = UserService(self.db_manager)
        
        # Current user and content frame
        self.current_user = None
        self.content_frame = None
        
        # Show login screen
        self.show_login_screen()
    
    def set_current_user(self, user):
        """Set the current logged-in user"""
        self.current_user = user
    
    def toggle_theme(self):
        """Toggle application theme"""
        self.theme_manager.toggle()
        self.theme_manager.apply_to_widget(self.root)
    
    def show_login_screen(self):
        """Show login screen"""
        LoginScreen(self.root, self).show()
    
    def show_register_screen(self):
        """Show registration screen"""
        RegisterScreen(self.root, self).show()
    
    def show_admin_dashboard(self):
        """Show admin dashboard"""
        AdminDashboard(self.root, self).show()
    
    def show_customer_dashboard(self):
        """Show customer dashboard"""
        CustomerDashboard(self.root, self).show()
    
    def run(self):
        """Run the application"""
        self.root.mainloop()
    
    def __del__(self):
        """Cleanup on exit"""
        if hasattr(self, 'db_manager'):
            self.db_manager.close()


if __name__ == "__main__":
    app = CinemaApp()
    app.run()