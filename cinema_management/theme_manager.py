"""
Theme management for the application
"""


class ThemeManager:
    """Manages application themes"""
    
    def __init__(self):
        self.themes = {
            'light': {
                'bg': '#f0f0f0',
                'fg': '#000000',
                'button_bg': '#4CAF50',
                'button_fg': '#ffffff',
                'frame_bg': '#ffffff',
                'entry_bg': '#ffffff',
                'entry_fg': '#000000'
            },
            'dark': {
                'bg': '#1e1e1e',
                'fg': '#ffffff',
                'button_bg': '#2196F3',
                'button_fg': '#ffffff',
                'frame_bg': '#2d2d2d',
                'entry_bg': '#3d3d3d',
                'entry_fg': '#ffffff'
            }
        }
        self.current_theme = 'light'
    
    def toggle(self):
        """Toggle between themes"""
        self.current_theme = 'dark' if self.current_theme == 'light' else 'light'
    
    def get_current_theme(self):
        """Get current theme colors"""
        return self.themes[self.current_theme]
    
    def apply_to_widget(self, widget):
        """Apply theme to a widget and its children recursively"""
        theme = self.get_current_theme()
        
        try:
            widget.configure(bg=theme['bg'])
        except:
            pass
        
        for child in widget.winfo_children():
            widget_type = child.winfo_class()
            
            try:
                if widget_type in ['Frame', 'Labelframe']:
                    child.configure(bg=theme['frame_bg'])
                    self.apply_to_widget(child)
                elif widget_type == 'Label':
                    child.configure(bg=theme['frame_bg'], fg=theme['fg'])
                elif widget_type == 'Button':
                    if 'theme_toggle' not in str(child):
                        child.configure(bg=theme['button_bg'], fg=theme['button_fg'])
                elif widget_type == 'Entry':
                    child.configure(bg=theme['entry_bg'], fg=theme['entry_fg'], 
                                  insertbackground=theme['fg'])
                elif widget_type in ['Text', 'Listbox']:
                    child.configure(bg=theme['entry_bg'], fg=theme['entry_fg'])
            except:
                pass