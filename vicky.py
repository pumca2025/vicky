import pandas as pd
import numpy as np
import tkinter as tk
from tkinter import messagebox, Toplevel, Listbox, Scrollbar, Label, Button, Frame, Entry, END, ACTIVE, LEFT, RIGHT, Y, X, BOTH
import string

# --- Data Setup ---
movies_data = {
    'Movie ID': [1, 2, 3, 4, 5],
    'Title': ['Inception', 'The Dark Knight', 'Interstellar', 'Dune', 'Parasite'],
    'Duration': ['2h 28m', '2h 32m', '2h 49m', '2h 35m', '2h 12m'],
    'Genre': ['Sci-Fi', 'Action', 'Sci-Fi', 'Sci-Fi', 'Thriller'],
    'Rating': ['PG-13', 'PG-13', 'PG-13', 'PG-13', 'R']
}
movies_df = pd.DataFrame(movies_data)

showtimes_data = {
    'Show ID': [101, 102, 103, 104, 105, 106, 107, 108],
    'Movie ID': [1, 1, 2, 3, 3, 4, 5, 5],
    'Time': ['10:00 AM', '01:30 PM', '04:00 PM', '11:00 AM', '07:00 PM', '02:00 PM', '05:00 PM', '08:00 PM'],
    'Price': [150, 150, 180, 200, 200, 170, 160, 160],
    'Seats': [
        [[True for _ in range(5)] for _ in range(5)], # 5x5 for Movie 1, Show 101
        [[True for _ in range(5)] for _ in range(5)], # 5x5 for Movie 1, Show 102
        [[True for _ in range(6)] for _ in range(6)], # 6x6 for Movie 2, Show 103
        [[True for _ in range(7)] for _ in range(7)], # 7x7 for Movie 3, Show 104
        [[True for _ in range(7)] for _ in range(7)], # 7x7 for Movie 3, Show 105
        [[True for _ in range(6)] for _ in range(6)], # 6x6 for Movie 4, Show 106
        [[True for _ in range(5)] for _ in range(5)], # 5x5 for Movie 5, Show 107
        [[True for _ in range(5)] for _ in range(5)], # 5x5 for Movie 5, Show 108
    ]
}
showtimes_df = pd.DataFrame(showtimes_data)

# --- User Data (New) ---
users_data = {
    'Username': ['admin', 'user1', 'test'],
    'Password': ['adminpass', 'pass123', 'testpass'], # In a real app, passwords should be hashed
    'IsAdmin': [True, False, False]
}
users_df = pd.DataFrame(users_data)


# --- GUI Application Class ---
class MovieBookingApp:
    def __init__(self, master):
        self.master = master
        master.title("Movie Ticket Booking System")
        master.geometry("800x600")
        master.resizable(False, False)

        # Styling
        self.bg_color = "#2c3e50"  # Dark blue/grey
        self.fg_color = "#ecf0f1"  # Light grey
        self.button_color = "#3498db"  # Blue
        self.button_hover_color = "#2980b9"  # Darker blue
        self.accent_color = "#f1c40f"  # Yellow
        self.header_font = ("Arial", 16, "bold")
        self.normal_font = ("Arial", 12)
        self.seat_font = ("Arial", 10, "bold")

        master.configure(bg=self.bg_color)

        self.current_movie_id = None
        self.current_show_id = None
        self.selected_seats = {}  # {seat_coord: (row, col)}
        self.seat_buttons = []  # To keep track of seat button widgets

        self.logged_in_user = None # Stores the username of the logged-in user
        self.is_admin = False # Stores admin status

        self.show_login_register_window()

    def show_login_register_window(self):
        # Clear existing widgets if any
        for widget in self.master.winfo_children():
            widget.destroy()

        login_register_frame = Frame(self.master, bg=self.bg_color, padx=50, pady=50)
        login_register_frame.pack(expand=True)

        Label(login_register_frame, text="Welcome!", font=("Arial", 24, "bold"),
              bg=self.bg_color, fg=self.accent_color).pack(pady=20)

        Label(login_register_frame, text="Username:", font=self.normal_font,
              bg=self.bg_color, fg=self.fg_color).pack(pady=5)
        self.username_entry = Entry(login_register_frame, font=self.normal_font, width=30, bd=2, relief="flat")
        self.username_entry.pack(pady=5)

        Label(login_register_frame, text="Password:", font=self.normal_font,
              bg=self.bg_color, fg=self.fg_color).pack(pady=5)
        self.password_entry = Entry(login_register_frame, font=self.normal_font, show="*", width=30, bd=2, relief="flat")
        self.password_entry.pack(pady=5)

        login_button = Button(login_register_frame, text="Login", font=self.normal_font,
                              command=self.login, bg=self.button_color,
                              fg=self.fg_color, padx=20, pady=10, relief="flat")
        login_button.pack(pady=15)

        Label(login_register_frame, text="Don't have an account?", font=self.normal_font,
              bg=self.bg_color, fg=self.fg_color).pack(pady=10)

        register_button = Button(login_register_frame, text="Register", font=self.normal_font,
                                 command=self.show_register_window, bg=self.accent_color,
                                 fg=self.bg_color, padx=20, pady=10, relief="flat")
        register_button.pack(pady=5)

    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        user_row = users_df[users_df['Username'] == username]

        if not user_row.empty and user_row['Password'].iloc[0] == password:
            self.logged_in_user = username
            self.is_admin = user_row['IsAdmin'].iloc[0]
            messagebox.showinfo("Login Successful", f"Welcome, {username}!")
            self.create_main_app_widgets() # Proceed to main application
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")

    def show_register_window(self):
        register_window = Toplevel(self.master)
        register_window.title("Register New Account")
        register_window.geometry("400x450")
        register_window.configure(bg=self.bg_color)
        register_window.transient(self.master) # Make it appear on top of the main window
        register_window.grab_set() # Disable interaction with the main window

        Label(register_window, text="--- Register ---", font=self.header_font,
              bg=self.bg_color, fg=self.fg_color).pack(pady=20)

        Label(register_window, text="New Username:", font=self.normal_font,
              bg=self.bg_color, fg=self.fg_color).pack(pady=5)
        new_username_entry = Entry(register_window, font=self.normal_font, width=30, bd=2, relief="flat")
        new_username_entry.pack(pady=5)

        Label(register_window, text="New Password:", font=self.normal_font,
              bg=self.bg_color, fg=self.fg_color).pack(pady=5)
        new_password_entry = Entry(register_window, font=self.normal_font, show="*", width=30, bd=2, relief="flat")
        new_password_entry.pack(pady=5)

        Label(register_window, text="Confirm Password:", font=self.normal_font,
              bg=self.bg_color, fg=self.fg_color).pack(pady=5)
        confirm_password_entry = Entry(register_window, font=self.normal_font, show="*", width=30, bd=2, relief="flat")
        confirm_password_entry.pack(pady=5)

        def perform_registration():
            global users_df # Declare global to modify the DataFrame
            username = new_username_entry.get()
            password = new_password_entry.get()
            confirm_password = confirm_password_entry.get()

            if not username or not password or not confirm_password:
                messagebox.showerror("Registration Failed", "All fields are required.", parent=register_window)
                return
            if password != confirm_password:
                messagebox.showerror("Registration Failed", "Passwords do not match.", parent=register_window)
                return
            if username in users_df['Username'].values:
                messagebox.showerror("Registration Failed", "Username already exists.", parent=register_window)
                return

            # Add new user (default to non-admin)
            new_user = pd.DataFrame([{'Username': username, 'Password': password, 'IsAdmin': False}])
            users_df = pd.concat([users_df, new_user], ignore_index=True)
            messagebox.showinfo("Registration Successful", "Account created successfully! You can now log in.", parent=register_window)
            register_window.destroy()

        register_btn = Button(register_window, text="Register", font=self.normal_font,
                              command=perform_registration, bg=self.button_color,
                              fg=self.fg_color, padx=15, pady=8, relief="flat")
        register_btn.pack(pady=20)

    def create_main_app_widgets(self):
        # Clear the login/register widgets
        for widget in self.master.winfo_children():
            widget.destroy()

        # Header
        header_frame = Frame(self.master, bg=self.accent_color, padx=10, pady=10)
        header_frame.pack(fill=X)
        header_text = f"Welcome, {self.logged_in_user}! {'(Admin)' if self.is_admin else ''}"
        header_label = Label(header_frame, text=header_text, font=("Arial", 20, "bold"), bg=self.accent_color, fg=self.bg_color)
        header_label.pack(side=LEFT, pady=5)

        logout_button = Button(header_frame, text="Logout", font=self.normal_font,
                               command=self.logout, bg="#e74c3c", # Red for logout
                               fg=self.fg_color, padx=10, pady=5, relief="flat")
        logout_button.pack(side=RIGHT, padx=5)


        # Main frame for movie list
        main_frame = Frame(self.master, bg=self.bg_color, padx=20, pady=20)
        main_frame.pack(fill=BOTH, expand=True)

        movie_list_label = Label(main_frame, text="--- Available Movies ---", font=self.header_font, bg=self.bg_color, fg=self.fg_color)
        movie_list_label.pack(pady=10)

        # Movie Listbox
        self.movie_listbox = Listbox(main_frame, font=self.normal_font, bg=self.bg_color, fg=self.fg_color,
                                     selectbackground=self.button_color, selectforeground=self.fg_color,
                                     borderwidth=0, highlightthickness=0, height=8)
        self.movie_listbox.pack(pady=10, padx=20, fill=X, expand=False)
        self.populate_movie_list()

        # Frame for buttons at the bottom
        button_frame = Frame(main_frame, bg=self.bg_color)
        button_frame.pack(pady=20)

        self.view_showtimes_button = Button(button_frame, text="View Showtimes", font=self.normal_font,
                                            command=self.show_showtimes_window, bg=self.button_color,
                                            fg=self.fg_color, padx=15, pady=8, relief="flat")
        self.view_showtimes_button.pack(side=LEFT, padx=10)

        # Admin Panel Button (only for admins)
        if self.is_admin:
            admin_button = Button(button_frame, text="Admin Panel", font=self.normal_font,
                                  command=self.show_admin_panel, bg="#f39c12", # Orange for admin
                                  fg=self.fg_color, padx=15, pady=8, relief="flat")
            admin_button.pack(side=LEFT, padx=10)

    def logout(self):
        self.logged_in_user = None
        self.is_admin = False
        messagebox.showinfo("Logged Out", "You have been successfully logged out.")
        self.show_login_register_window() # Go back to login screen

    def show_admin_panel(self):
        if not self.is_admin:
            messagebox.showerror("Access Denied", "You do not have administrative privileges.")
            return

        admin_window = Toplevel(self.master)
        admin_window.title("Admin Panel")
        admin_window.geometry("600x400")
        admin_window.configure(bg=self.bg_color)

        Label(admin_window, text="--- Admin Functions ---", font=self.header_font,
              bg=self.bg_color, fg=self.fg_color).pack(pady=20)

        # Example Admin functionality: View all users
        Button(admin_window, text="View All Users", font=self.normal_font,
               command=self.view_all_users, bg=self.button_color,
               fg=self.fg_color, padx=15, pady=8, relief="flat").pack(pady=10)
        
        # Example Admin functionality: Add Movie (Placeholder)
        Button(admin_window, text="Add New Movie (Placeholder)", font=self.normal_font,
               command=lambda: messagebox.showinfo("Admin Function", "This would open a window to add a new movie."),
               bg=self.button_color, fg=self.fg_color, padx=15, pady=8, relief="flat").pack(pady=10)

    def view_all_users(self):
        users_display_window = Toplevel(self.master)
        users_display_window.title("All Registered Users")
        users_display_window.geometry("400x300")
        users_display_window.configure(bg=self.bg_color)

        Label(users_display_window, text="--- Registered Users ---", font=self.header_font,
              bg=self.bg_color, fg=self.fg_color).pack(pady=10)

        user_list_text = tk.Text(users_display_window, font=self.normal_font, bg=self.bg_color, fg=self.fg_color,
                                 height=10, width=40, borderwidth=0, highlightthickness=0)
        user_list_text.pack(pady=10, padx=20)
        
        for index, row in users_df.iterrows():
            admin_status = "(Admin)" if row['IsAdmin'] else ""
            user_list_text.insert(END, f"Username: {row['Username']} {admin_status}\n")
        user_list_text.config(state="disabled") # Make text read-only


    def populate_movie_list(self):
        self.movie_listbox.delete(0, END)
        for index, row in movies_df.iterrows():
            display_text = (f"{row['Movie ID']}. {row['Title']} ({row['Duration']}, {row['Genre']}) - "
                            f"Rating: {row['Rating']}")
            self.movie_listbox.insert(END, display_text)

    def show_showtimes_window(self):
        selected_index = self.movie_listbox.curselection()
        if not selected_index:
            messagebox.showwarning("No Movie Selected", "Please select a movie from the list.")
            return

        movie_id_str = self.movie_listbox.get(selected_index[0]).split('.')[0]
        self.current_movie_id = int(movie_id_str)

        movie_title = movies_df[movies_df['Movie ID'] == self.current_movie_id]['Title'].iloc[0]

        showtimes_window = Toplevel(self.master)
        showtimes_window.title(f"Showtimes for {movie_title}")
        showtimes_window.geometry("500x400")
        showtimes_window.configure(bg=self.bg_color)

        Label(showtimes_window, text=f"--- Showtimes for {movie_title} ---", font=self.header_font,
              bg=self.bg_color, fg=self.fg_color).pack(pady=10)

        self.showtime_listbox = Listbox(showtimes_window, font=self.normal_font, bg=self.bg_color, fg=self.fg_color,
                                        selectbackground=self.button_color, selectforeground=self.fg_color,
                                        borderwidth=0, highlightthickness=0, height=8)
        self.showtime_listbox.pack(pady=10, padx=20, fill=X, expand=False)

        movie_showtimes = showtimes_df[showtimes_df['Movie ID'] == self.current_movie_id]
        if movie_showtimes.empty:
            self.showtime_listbox.insert(END, "No showtimes available for this movie.")
            Button(showtimes_window, text="Close", command=showtimes_window.destroy,
                   font=self.normal_font, bg=self.button_color, fg=self.fg_color, padx=15, pady=8, relief="flat").pack(pady=20)
            return

        for index, row in movie_showtimes.iterrows():
            self.showtime_listbox.insert(END, f"Show ID: {row['Show ID']} | Time: {row['Time']} | Price: Rs.{row['Price']:.2f}")

        select_show_button = Button(showtimes_window, text="Select Showtime & Book Seats", font=self.normal_font,
                                    command=lambda: self.show_seat_selection_window(showtimes_window),
                                    bg=self.button_color, fg=self.fg_color, padx=15, pady=8, relief="flat")
        select_show_button.pack(pady=20)

    def show_seat_selection_window(self, prev_window):
        selected_index = self.showtime_listbox.curselection()
        if not selected_index:
            messagebox.showwarning("No Showtime Selected", "Please select a showtime from the list.")
            return

        # Extract the show_id_str BEFORE destroying the previous window
        show_id_str = self.showtime_listbox.get(selected_index[0]).split(':')[1].split('|')[0].strip()
        self.current_show_id = int(show_id_str)

        prev_window.destroy() # Now it's safe to destroy the showtimes window

        show_row = showtimes_df[showtimes_df['Show ID'] == self.current_show_id]
        if show_row.empty:
            messagebox.showerror("Error", "Invalid Show ID selected.")
            return

        movie_title = movies_df[movies_df['Movie ID'] == self.current_movie_id]['Title'].iloc[0]
        show_time = show_row['Time'].iloc[0]
        self.show_price = show_row['Price'].iloc[0]
        self.seats_grid = show_row['Seats'].iloc[0] # Get the actual 2D list of seats

        seat_selection_window = Toplevel(self.master)
        seat_selection_window.title(f"Book Seats for {movie_title} - {show_time}")
        seat_selection_window.geometry("700x700")
        seat_selection_window.configure(bg=self.bg_color)

        Label(seat_selection_window, text=f"--- Select Your Seats for {movie_title} ---", font=self.header_font,
              bg=self.bg_color, fg=self.fg_color).pack(pady=10)

        # Seating grid frame
        seating_frame = Frame(seat_selection_window, bg=self.bg_color)
        seating_frame.pack(pady=20)

        num_rows = len(self.seats_grid)
        num_cols = len(self.seats_grid[0])

        # Column headers
        Label(seating_frame, text="", bg=self.bg_color).grid(row=0, column=0, padx=5, pady=5) # Empty for row header alignment
        for c in range(num_cols):
            Label(seating_frame, text=str(c + 1), font=self.seat_font, bg=self.bg_color, fg=self.fg_color).grid(row=0, column=c + 1, padx=5, pady=5)

        self.seat_buttons = [] # Clear previous seat buttons
        for r in range(num_rows):
            # Row headers (A, B, C...)
            Label(seating_frame, text=string.ascii_uppercase[r], font=self.seat_font, bg=self.bg_color, fg=self.fg_color).grid(row=r + 1, column=0, padx=5, pady=5)
            row_buttons = []
            for c in range(num_cols):
                seat_available = self.seats_grid[r][c]
                seat_coord = f"{string.ascii_uppercase[r]}{c + 1}"
                button_color = "#2ecc71" if seat_available else "#e74c3c" # Green for available, Red for booked
                button_state = "normal" if seat_available else "disabled"

                seat_button = Button(seating_frame, text=seat_coord, font=self.seat_font,
                                     bg=button_color, fg=self.fg_color,
                                     width=4, height=2, relief="raised", state=button_state,
                                     command=lambda r=r, c=c, coord=seat_coord: self.toggle_seat_selection(r, c, coord))
                seat_button.grid(row=r + 1, column=c + 1, padx=3, pady=3)
                row_buttons.append(seat_button)
            self.seat_buttons.append(row_buttons)

        # Selected seats and total price display
        bottom_frame = Frame(seat_selection_window, bg=self.bg_color)
        bottom_frame.pack(pady=20, fill=X)

        self.selected_seats_label = Label(bottom_frame, text="Selected Seats: None", font=self.normal_font, bg=self.bg_color, fg=self.fg_color)
        self.selected_seats_label.pack(pady=5)

        self.total_price_label = Label(bottom_frame, text="Total Price: Rs.0.00", font=self.normal_font, bg=self.bg_color, fg=self.fg_color)
        self.total_price_label.pack(pady=5)

        # Booking buttons
        book_confirm_button = Button(bottom_frame, text="Confirm Booking", font=self.normal_font,
                                     command=lambda: self.confirm_booking(seat_selection_window),
                                     bg=self.button_color, fg=self.fg_color, padx=15, pady=8, relief="flat")
        book_confirm_button.pack(side=LEFT, padx=20)

        cancel_button = Button(bottom_frame, text="Cancel", font=self.normal_font,
                               command=seat_selection_window.destroy,
                               bg="#e74c3c", fg=self.fg_color, padx=15, pady=8, relief="flat")
        cancel_button.pack(side=RIGHT, padx=20)

        self.update_booking_summary() # Initial update

    def toggle_seat_selection(self, row, col, seat_coord):
        current_button = self.seat_buttons[row][col]

        if seat_coord in self.selected_seats:
            # Deselect seat
            del self.selected_seats[seat_coord]
            current_button.config(bg="#2ecc71") # Change back to available color (green)
        else:
            # Select seat
            self.selected_seats[seat_coord] = (row, col)
            current_button.config(bg=self.accent_color) # Change to selected color (yellow)

        self.update_booking_summary()

    def update_booking_summary(self):
        booked_coords_list = sorted(self.selected_seats.keys())
        total_price = len(booked_coords_list) * self.show_price
        self.selected_seats_label.config(text=f"Selected Seats: {', '.join(booked_coords_list) if booked_coords_list else 'None'}")
        self.total_price_label.config(text=f"Total Price: Rs.{total_price:.2f}")

    def confirm_booking(self, seat_selection_window):
        if not self.selected_seats:
            messagebox.showwarning("No Seats Selected", "Please select at least one seat to book.")
            return

        # Update the actual seats_grid in showtimes_df
        show_index = showtimes_df[showtimes_df['Show ID'] == self.current_show_id].index[0]
        current_seats_grid = showtimes_df.loc[show_index, 'Seats']

        for seat_coord, (r, c) in self.selected_seats.items():
            if not current_seats_grid[r][c]: # Double check if seat wasn't booked by someone else (basic)
                messagebox.showerror("Booking Error", f"Seat {seat_coord} was just booked by someone else. Please re-select.")
                return
            current_seats_grid[r][c] = False # Mark as booked

        # Update the DataFrame
        showtimes_df.at[show_index, 'Seats'] = current_seats_grid # This line is crucial to save changes

        booked_coords_list = sorted(self.selected_seats.keys())
        total_price = len(booked_coords_list) * self.show_price

        messagebox.showinfo("Booking Confirmation",
                            f"Booking Successful!\n"
                            f"Movie: {movies_df[movies_df['Movie ID'] == self.current_movie_id]['Title'].iloc[0]}\n"
                            f"Show ID: {self.current_show_id}\n"
                            f"Seats: {', '.join(booked_coords_list)}\n"
                            f"Total Price: Rs.{total_price:.2f}")

        seat_selection_window.destroy()
        self.selected_seats = {} # Reset selected seats for next booking
        # No need to reset current_movie_id/show_id as they are set again when selecting a movie/show

# --- Run the GUI ---
if __name__ == "__main__":
    root = tk.Tk()
    app = MovieBookingApp(root)
    root.mainloop()
