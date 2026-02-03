import tkinter as tk
from tkinter import messagebox
import math

# ================= CONSTANTS =================
g = 9.8        # gravity m/s²
FPS = 60       # frames per second
DT = 1 / FPS
ANIMATION_SPEED = 1.0  # adjust speed of animation

# ================= PHYSICS =================


def get_trajectory(v0, angle_deg):
    """Calculate projectile motion coordinates."""
    angle = math.radians(angle_deg)
    t_flight = 2 * v0 * math.sin(angle) / g
    t = []
    x, y = [], []
    t_curr = 0
    while t_curr <= t_flight:
        t.append(t_curr)
        x.append(v0 * math.cos(angle) * t_curr)
        y_curr = v0 * math.sin(angle) * t_curr - 0.5 * g * t_curr**2
        y.append(max(y_curr, 0))  # prevent below ground
        t_curr += DT / ANIMATION_SPEED
    return x, y, t_flight

# ================= MAIN APP =================


class ProjectileApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🚀 Fun Projectile Game for Kids 🚀")
        self.root.geometry("900x700")
        self.root.configure(bg="#FFF0F5")

        # Canvas for animation
        self.canvas = tk.Canvas(root, width=800, height=480, bg="#A7DFFF",
                                highlightthickness=0)
        self.canvas.pack(pady=15)
        self.ground_y = 420

        # Trajectory and rocket
        self.trail_dots = []
        self.path_line = None
        self.rocket = None
        self.after_id = None

        # UI
        self.setup_ui()
        self.draw_static_elements()

    def setup_ui(self):
        frame = tk.Frame(self.root, bg="#FFF0F5")
        frame.pack(pady=10)

        # Speed entry
        tk.Label(frame, text="Speed (m/s):", font=("Comic Sans MS", 13),
                 bg="#FFF0F5").grid(row=0, column=0, padx=12)
        self.speed_entry = tk.Entry(frame, width=7, font=("Comic Sans MS", 13))
        self.speed_entry.grid(row=0, column=1, padx=5)
        self.speed_entry.insert(0, "20")

        # Angle entry
        tk.Label(frame, text="Angle (°):", font=("Comic Sans MS", 13),
                 bg="#FFF0F5").grid(row=0, column=2, padx=25)
        self.angle_entry = tk.Entry(frame, width=7, font=("Comic Sans MS", 13))
        self.angle_entry.grid(row=0, column=3, padx=5)
        self.angle_entry.insert(0, "45")

        # Launch button
        tk.Button(frame, text="🚀 LAUNCH!", command=self.start,
                  font=("Comic Sans MS", 14, "bold"), bg="#FF5252", fg="white",
                  padx=20, pady=10).grid(row=0, column=4, padx=40)

        # Results label
        self.result_label = tk.Label(self.root, text="", font=("Comic Sans MS", 14, "bold"),
                                     bg="#FFF0F5", fg="#1B5E20")
        self.result_label.pack(pady=8)

    def draw_static_elements(self):
        # Ground
        self.canvas.create_line(40, self.ground_y, 760, self.ground_y,
                                fill="#43A047", width=8)
        self.canvas.create_text(120, self.ground_y + 30, text="GROUND",
                                font=("Comic Sans MS", 13), fill="#2E7D32")
        # X-axis label
        self.canvas.create_text(400, self.ground_y + 50,
                                text="Distance (m) →", font=("Arial", 14, "bold"),
                                fill="#01579B")
        # Y-axis label
        self.canvas.create_text(25, 240, text="↑ Height (m)", font=("Arial", 14, "bold"),
                                fill="#01579B", angle=90)
        # Y-axis line
        self.canvas.create_line(
            35, 70, 35, self.ground_y, fill="black", width=2)

    def draw_ticks(self):
        self.canvas.delete("ticks")
        # X-axis ticks
        num_ticks_x = 6
        max_x = max(self.x_data) * 1.15 if len(self.x_data) > 0 else 100
        dist_per_tick = max_x / (num_ticks_x - 1)
        tick_width = 720 / (num_ticks_x - 1)
        for i in range(num_ticks_x):
            px = 40 + i * tick_width
            dist = i * dist_per_tick
            self.canvas.create_line(px, self.ground_y, px, self.ground_y + 10,
                                    fill="black", width=2, tags="ticks")
            self.canvas.create_text(px, self.ground_y + 25, text=f"{dist:.1f}",
                                    font=("Arial", 11, "bold"), tags="ticks", fill="black")
        # Y-axis ticks
        num_ticks_y = 5
        max_y = max(self.y_data) * 1.25 if len(self.y_data) > 0 else 50
        tick_height_px = 350 / (num_ticks_y - 1)
        height_per_tick = max_y / (num_ticks_y - 1)
        for j in range(num_ticks_y):
            py = self.ground_y - j * tick_height_px
            h = j * height_per_tick
            self.canvas.create_line(
                35, py, 45, py, fill="black", width=2, tags="ticks")
            self.canvas.create_text(25, py, text=f"{h:.1f}", font=("Arial", 11, "bold"),
                                    tags="ticks", fill="black", anchor="e")

    def start(self):
        # Get speed and angle
        try:
            v0 = float(self.speed_entry.get())
            angle = float(self.angle_entry.get())
        except ValueError:
            messagebox.showerror("Error", "Please enter numbers only!")
            return
        if v0 <= 0 or angle < 0 or angle > 90:
            messagebox.showerror("Error", "Speed > 0\nAngle 0°–90°")
            return

        self.stop_animation()
        self.canvas.delete("path")
        self.canvas.delete("trail")
        self.canvas.delete("rocket")
        if self.path_line:
            self.canvas.delete(self.path_line)
        if self.rocket_body:
            self.canvas.delete(self.rocket_body)
        if self.rocket_window:
            self.canvas.delete(self.rocket_window)
        if self.rocket_flame:
            self.canvas.delete(self.rocket_flame)
        if self.height_text:
            self.canvas.delete(self.height_text)

        # Get trajectory
        x, y, t_flight = get_trajectory(v0, angle)
        h_max = max(y) if len(y) > 0 else 10
        range_dist = x[-1] if len(x) > 0 else 0
        self.result_label.config(
            text=f"Max Height: {h_max:.1f} m     •     Range: {range_dist:.1f} m"
        )

        # Scaling
        max_x = max(x) * 1.15 if max(x) > 0 else 100
        max_y = h_max * 1.25 if h_max > 0 else 50
        self.x_scale = 720 / max_x
        self.y_scale = (self.ground_y - 70) / max_y

        self.x_data = x
        self.y_data = y
        self.current_index = 0

        # Draw ticks and rocket
        self.draw_ticks()
        self.path_line = self.canvas.create_line(0, 0, 0, 0,
                                                 fill="#1976D2", width=5, tags="path", smooth=True)
        # Create rocket as a proper shape instead of emoji
        self.rocket_body = None
        self.rocket_flame = None
        self.height_text = None
        self.create_rocket()
        self.path_points = []
        self.animate()

    def create_rocket(self):
        """Create a rocket shape with body and flame"""
        # Rocket body (triangle shape)
        self.rocket_body = self.canvas.create_polygon(
            0, 0, 30, -8, 30, 8, 0, 0,
            fill="#FF5252", outline="#D32F2F", width=2, tags="rocket"
        )
        
        # Rocket window
        self.rocket_window = self.canvas.create_oval(
            8, -3, 14, 3,
            fill="#64B5F6", outline="#1976D2", width=1, tags="rocket"
        )
        
        # Rocket flame (initially hidden)
        self.rocket_flame = self.canvas.create_polygon(
            0, -5, -15, 0, 0, 5,
            fill="#FFA726", outline="#FF6F00", width=1, tags="rocket", state="hidden"
        )
        
        # Height text
        self.height_text = self.canvas.create_text(
            0, 0, text="", font=("Arial", 10, "bold"), 
            fill="#D32F2F", tags="rocket"
        )
    
    def update_rocket(self, cx, cy, x_m, y_m):
        """Update rocket position and rotation based on trajectory"""
        # Calculate rocket angle based on velocity direction
        if self.current_index > 0 and self.current_index < len(self.x_data) - 1:
            # Get previous and next points to calculate trajectory angle
            prev_x = self.x_data[self.current_index - 1]
            prev_y = self.y_data[self.current_index - 1]
            next_x = self.x_data[min(self.current_index + 1, len(self.x_data) - 1)]
            next_y = self.y_data[min(self.current_index + 1, len(self.y_data) - 1)]
            
            # Calculate angle of motion
            dx = next_x - prev_x
            dy = next_y - prev_y
            angle = math.atan2(-dy, dx)  # Negative dy because canvas y is inverted
        else:
            angle = 0
        
        # Rocket dimensions
        rocket_length = 30
        rocket_width = 16
        
        # Calculate rocket corners with rotation
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        
        # Front point (nose)
        front_x = cx + rocket_length/2 * cos_a
        front_y = cy - rocket_length/2 * sin_a
        
        # Back corners
        back_x = cx - rocket_length/2 * cos_a
        back_y = cy + rocket_length/2 * sin_a
        
        back_top_x = back_x - rocket_width/2 * sin_a
        back_top_y = back_y - rocket_width/2 * cos_a
        
        back_bottom_x = back_x + rocket_width/2 * sin_a
        back_bottom_y = back_y + rocket_width/2 * cos_a
        
        # Update rocket body
        self.canvas.coords(self.rocket_body, 
                          front_x, front_y,
                          back_top_x, back_top_y,
                          back_bottom_x, back_bottom_y)
        
        # Update window position
        window_x = cx + 5 * cos_a
        window_y = cy - 5 * sin_a
        self.canvas.coords(self.rocket_window,
                          window_x - 3, window_y - 3,
                          window_x + 3, window_y + 3)
        
        # Update flame (show during ascent)
        if y_m > 0.1:  # Show flame when rocket is above ground
            flame_x = back_x - 10 * cos_a
            flame_y = back_y + 10 * sin_a
            self.canvas.coords(self.rocket_flame,
                              back_x, back_y,
                              flame_x - 5 * sin_a, flame_y + 5 * cos_a,
                              flame_x + 5 * sin_a, flame_y - 5 * cos_a)
            self.canvas.itemconfig(self.rocket_flame, state="normal")
        else:
            self.canvas.itemconfig(self.rocket_flame, state="hidden")
        
        # Update height text
        self.canvas.coords(self.height_text, cx, cy - 25)
        self.canvas.itemconfig(self.height_text, text=f"{y_m:.1f}m")

    def animate(self):
        if self.current_index >= len(self.x_data):
            return
        x_m = self.x_data[self.current_index]
        y_m = self.y_data[self.current_index]
        cx = 40 + x_m * self.x_scale
        cy = self.ground_y - y_m * self.y_scale

        # Update rocket position and rotation
        self.update_rocket(cx, cy, x_m, y_m)

        # Path
        self.path_points.append((cx, cy))
        if len(self.path_points) >= 2:
            flat_points = [
                coord for point in self.path_points for coord in point]
            self.canvas.coords(self.path_line, *flat_points)

        # Trail dots
        if self.current_index % 4 == 0:
            dot = self.canvas.create_oval(cx - 6, cy - 6, cx + 6, cy + 6,
                                          fill="#FF80AB", outline="", tags="trail")
            self.trail_dots.append(dot)
            if len(self.trail_dots) > 25:
                old = self.trail_dots.pop(0)
                self.canvas.delete(old)

        self.current_index += 1
        self.after_id = self.root.after(16, self.animate)

    def stop_animation(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
            self.after_id = None


if __name__ == "__main__":
    root = tk.Tk()
    app = ProjectileApp(root)
    root.mainloop()
