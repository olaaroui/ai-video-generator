import tkinter as tk
from tkinter import messagebox
import math

# --- CONFIGURATION ---
BG_COLOR = "#2d2438"       # Dark Purple/Grey
TXT_COLOR = "#FFFFFF"
ACCENT_COLOR = "#d957d9"   # Neon Purple
FONT_HUGE = ("Segoe UI Light", 60)
FONT_BTN_TXT = ("Segoe UI", 12, "bold")

# Button Colors
BTN_START_COLOR = "#00e676"  # Bright Green
BTN_RESET_COLOR = "#ff5252"  # Red
BTN_PAUSE_COLOR = "#ffffff"  # White

class PillButton(tk.Canvas):
    """
    Pill Button with Top-Down Sliding Animation and masked corners.
    """
    def __init__(self, parent, text, accent_color, command, width=140, height=50):
        super().__init__(parent, width=width, height=height, bg=BG_COLOR, highlightthickness=0)
        self.command = command
        self.text_str = text
        self.accent = accent_color
        self.w = width
        self.h = height
        
        # Animation State
        self.fill_pct = 0.0 # 0.0 to 1.0
        self.target_pct = 0.0
        
        # Pre-calculate Corner Mask Points
        self.mask_points_tl = self._make_corner_mask(0, 0, height/2, "tl")
        self.mask_points_tr = self._make_corner_mask(width, 0, height/2, "tr")
        self.mask_points_bl = self._make_corner_mask(0, height, height/2, "bl")
        self.mask_points_br = self._make_corner_mask(width, height, height/2, "br")

        # Bindings
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<Button-1>", self.on_click)
        
        self.draw()

    def _make_corner_mask(self, cx, cy, r, corner_type):
        points = []
        if corner_type == "tl": points.append((cx, cy))
        elif corner_type == "tr": points.append((cx, cy))
        elif corner_type == "bl": points.append((cx, cy))
        elif corner_type == "br": points.append((cx, cy))

        steps = 10
        for i in range(steps + 1):
            if corner_type == "tl":
                theta = math.radians(180 + (90 * i / steps))
                px = r + r * math.cos(theta)
                py = r + r * math.sin(theta)
                points.append((px, py))
            elif corner_type == "tr":
                theta = math.radians(270 + (90 * i / steps))
                px = (cx - r) + r * math.cos(theta)
                py = r + r * math.sin(theta)
                points.append((px, py))
            elif corner_type == "bl":
                theta = math.radians(90 + (90 * i / steps))
                px = r + r * math.cos(theta)
                py = (cy - r) + r * math.sin(theta)
                points.append((px, py))
            elif corner_type == "br":
                theta = math.radians(0 + (90 * i / steps))
                px = (cx - r) + r * math.cos(theta)
                py = (cy - r) + r * math.sin(theta)
                points.append((px, py))
        return points

    def draw(self):
        self.delete("all")
        r = self.h / 2
        fill_y = self.h * self.fill_pct

        if self.fill_pct > 0:
            self.create_rectangle(0, 0, self.w, fill_y, fill=self.accent, width=0)

        self.create_polygon(self.mask_points_tl, fill=BG_COLOR, outline=BG_COLOR)
        self.create_polygon(self.mask_points_tr, fill=BG_COLOR, outline=BG_COLOR)
        self.create_polygon(self.mask_points_bl, fill=BG_COLOR, outline=BG_COLOR)
        self.create_polygon(self.mask_points_br, fill=BG_COLOR, outline=BG_COLOR)

        self.create_line(r, 0, self.w-r, 0, fill=self.accent, width=2)
        self.create_line(r, self.h, self.w-r, self.h, fill=self.accent, width=2)
        self.create_arc(0, 0, self.h, self.h, start=90, extent=180, style=tk.ARC, outline=self.accent, width=2)
        self.create_arc(self.w-self.h, 0, self.w, self.h, start=270, extent=180, style=tk.ARC, outline=self.accent, width=2)

        txt_col = BG_COLOR if self.fill_pct > 0.5 else self.accent
        self.create_text(self.w/2, self.h/2, text=self.text_str, font=FONT_BTN_TXT, fill=txt_col)

    def on_enter(self, e):
        self.target_pct = 1.0
        self.animate()

    def on_leave(self, e):
        self.target_pct = 0.0
        self.animate()

    def on_click(self, e):
        if self.command:
            self.command()

    def animate(self):
        step = 0.1
        if self.fill_pct < self.target_pct:
            self.fill_pct += step
            if self.fill_pct > self.target_pct: self.fill_pct = self.target_pct
        elif self.fill_pct > self.target_pct:
            self.fill_pct -= step
            if self.fill_pct < self.target_pct: self.fill_pct = self.target_pct
        
        self.draw()

        if self.fill_pct != self.target_pct:
            self.after(20, self.animate)

    def update_text(self, text):
        self.text_str = text
        self.draw()


class DraggableNum(tk.Label):
    """
    Intelligent Draggable Label.
    Click Left side -> Fast Change (Steps of 10)
    Click Right side -> Precision Change (Steps of 1)
    """
    def __init__(self, parent, max_val, start_val=0):
        super().__init__(parent, text=f"{start_val:02d}", font=FONT_HUGE, bg=BG_COLOR, fg=TXT_COLOR, cursor="sb_v_double_arrow")
        self.value = start_val
        self.max_val = max_val
        
        self.start_y = 0
        self.start_val_on_click = 0
        self.step_size = 1 # Will vary based on click location
        
        self.bind("<Button-1>", self.on_click)
        self.bind("<B1-Motion>", self.on_drag)
        self.bind("<Enter>", lambda e: self.config(fg=ACCENT_COLOR))
        self.bind("<Leave>", lambda e: self.config(fg=TXT_COLOR))

    def on_click(self, event):
        self.start_y = event.y_root
        self.start_val_on_click = self.value
        
        # --- NEW LOGIC START ---
        # Determine widget width
        w = self.winfo_width()
        # If clicked on the left half (Tens Digit), move fast
        if event.x < w / 2:
            self.step_size = 10
        else:
            # If clicked on the right half (Units Digit), move slow
            self.step_size = 1
        # --- NEW LOGIC END ---
        
        return "break"

    def on_drag(self, event):
        # Sensitivity: How many pixels mouse must move to change value
        # 10 pixels feels smoother for "Fast" mode than 5
        sensitivity = 10 
        
        # Calculate how many "ticks" we moved
        ticks = (self.start_y - event.y_root) // sensitivity
        
        # Calculate change based on Step Size (1 or 10)
        total_change = ticks * self.step_size
        
        self.value = (self.start_val_on_click + total_change) % (self.max_val + 1)
        self.config(text=f"{self.value:02d}")
        return "break"

    def get_value(self):
        return self.value

class RollingLabel(tk.Canvas):
    def __init__(self, parent, width=85, height=100, bg=BG_COLOR):
        super().__init__(parent, width=width, height=height, bg=bg, highlightthickness=0)
        self.current_val = "00"
        self.text_id = self.create_text(width/2, height/2, text="00", font=FONT_HUGE, fill=TXT_COLOR)
        self.height = height
        self.width = width

    def set_value(self, new_val):
        if new_val == self.current_val: return
        next_id = self.create_text(self.width/2, self.height*1.5, text=new_val, font=FONT_HUGE, fill=TXT_COLOR)
        self.animate_scroll(self.text_id, next_id)
        self.current_val = new_val
        self.text_id = next_id 

    def animate_scroll(self, old_id, new_id):
        self.move(old_id, 0, -10)
        self.move(new_id, 0, -10)
        if self.coords(new_id)[1] <= self.height/2:
            self.delete(old_id)
            self.coords(new_id, self.width/2, self.height/2)
        else:
            self.after(10, lambda: self.animate_scroll(old_id, new_id))

class App:
    def __init__(self, root):
        self.root = root
        self.root.geometry("400x250")
        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)
        self.root.configure(bg=BG_COLOR)

        self.running = False
        self.paused = False
        self.total_seconds = 0

        # --- SETUP VIEW ---
        self.setup_frame = tk.Frame(root, bg=BG_COLOR)
        self.setup_frame.pack(expand=True, fill='both')
        self.setup_frame.bind('<Button-1>', self.win_start_move)
        self.setup_frame.bind('<B1-Motion>', self.win_do_move)

        # Close X
        self.btn_close = tk.Label(self.setup_frame, text="✕", bg=BG_COLOR, fg="#666", font=("Arial", 11), cursor="hand2")
        self.btn_close.place(x=375, y=5)
        self.btn_close.bind("<Button-1>", lambda e: root.destroy())
        self.btn_close.bind("<Enter>", lambda e: self.btn_close.config(fg="white"))
        self.btn_close.bind("<Leave>", lambda e: self.btn_close.config(fg="#666"))

        # Inputs
        self.input_cont = tk.Frame(self.setup_frame, bg=BG_COLOR)
        self.input_cont.pack(pady=(20, 0))
        self.input_cont.bind('<Button-1>', self.win_start_move)
        self.input_cont.bind('<B1-Motion>', self.win_do_move)

        self.in_h = DraggableNum(self.input_cont, max_val=23)
        self.in_h.pack(side=tk.LEFT)
        self.sep1 = tk.Label(self.input_cont, text=":", font=FONT_HUGE, fg="#444", bg=BG_COLOR)
        self.sep1.pack(side=tk.LEFT)
        self.sep1.bind('<Button-1>', self.win_start_move) 
        self.sep1.bind('<B1-Motion>', self.win_do_move)
        
        self.in_m = DraggableNum(self.input_cont, max_val=59, start_val=15)
        self.in_m.pack(side=tk.LEFT)
        self.sep2 = tk.Label(self.input_cont, text=":", font=FONT_HUGE, fg="#444", bg=BG_COLOR)
        self.sep2.pack(side=tk.LEFT)
        self.sep2.bind('<Button-1>', self.win_start_move)
        self.sep2.bind('<B1-Motion>', self.win_do_move)

        self.in_s = DraggableNum(self.input_cont, max_val=59)
        self.in_s.pack(side=tk.LEFT)

        # Start Button
        self.btn_cont_setup = tk.Frame(self.setup_frame, bg=BG_COLOR)
        self.btn_cont_setup.pack(side=tk.BOTTOM, pady=30)
        
        self.btn_start = PillButton(self.btn_cont_setup, text="START", accent_color=BTN_START_COLOR, command=self.start_timer, width=160, height=50)
        self.btn_start.pack()

        # --- COUNTDOWN VIEW ---
        self.timer_frame = tk.Frame(root, bg=BG_COLOR)
        self.timer_frame.bind('<Button-1>', self.win_start_move)
        self.timer_frame.bind('<B1-Motion>', self.win_do_move)

        self.btn_close_2 = tk.Label(self.timer_frame, text="✕", bg=BG_COLOR, fg="#666", font=("Arial", 11), cursor="hand2")
        self.btn_close_2.place(x=375, y=5)
        self.btn_close_2.bind("<Button-1>", lambda e: root.destroy())
        self.btn_close_2.bind("<Enter>", lambda e: self.btn_close_2.config(fg="white"))
        self.btn_close_2.bind("<Leave>", lambda e: self.btn_close_2.config(fg="#666"))
        
        self.display_cont = tk.Frame(self.timer_frame, bg=BG_COLOR)
        self.display_cont.pack(pady=(20, 0))
        self.display_cont.bind('<Button-1>', self.win_start_move)
        self.display_cont.bind('<B1-Motion>', self.win_do_move)

        self.roll_h = RollingLabel(self.display_cont)
        self.roll_h.pack(side=tk.LEFT)
        tk.Label(self.display_cont, text=":", font=FONT_HUGE, bg=BG_COLOR, fg="#444").pack(side=tk.LEFT)
        self.roll_m = RollingLabel(self.display_cont)
        self.roll_m.pack(side=tk.LEFT)
        tk.Label(self.display_cont, text=":", font=FONT_HUGE, bg=BG_COLOR, fg="#444").pack(side=tk.LEFT)
        self.roll_s = RollingLabel(self.display_cont)
        self.roll_s.pack(side=tk.LEFT)

        # Control Buttons
        self.btn_cont_timer = tk.Frame(self.timer_frame, bg=BG_COLOR)
        self.btn_cont_timer.pack(side=tk.BOTTOM, pady=30)
        self.btn_cont_timer.bind('<Button-1>', self.win_start_move)
        self.btn_cont_timer.bind('<B1-Motion>', self.win_do_move)

        self.btn_pause = PillButton(self.btn_cont_timer, text="PAUSE", accent_color=BTN_PAUSE_COLOR, command=self.toggle_pause, width=120, height=50)
        self.btn_pause.pack(side=tk.LEFT, padx=15)

        self.btn_reset = PillButton(self.btn_cont_timer, text="RESET", accent_color=BTN_RESET_COLOR, command=self.reset_timer, width=120, height=50)
        self.btn_reset.pack(side=tk.LEFT, padx=15)

    # --- WINDOW DRAG ---
    def win_start_move(self, event):
        self.x = event.x
        self.y = event.y

    def win_do_move(self, event):
        deltax = event.x - self.x
        deltay = event.y - self.y
        x = self.root.winfo_x() + deltax
        y = self.root.winfo_y() + deltay
        self.root.geometry(f"+{x}+{y}")

    # --- TIMER LOGIC ---
    def start_timer(self):
        h = self.in_h.get_value()
        m = self.in_m.get_value()
        s = self.in_s.get_value()
        
        self.total_seconds = (h * 3600) + (m * 60) + s
        
        if self.total_seconds > 0:
            self.running = True
            self.paused = False
            self.btn_pause.update_text("PAUSE")
            
            self.setup_frame.pack_forget()
            self.timer_frame.pack(expand=True, fill='both')
            
            self.roll_h.itemconfig(self.roll_h.text_id, text=f"{h:02d}")
            self.roll_h.current_val = f"{h:02d}"
            self.roll_m.itemconfig(self.roll_m.text_id, text=f"{m:02d}")
            self.roll_m.current_val = f"{m:02d}"
            self.roll_s.itemconfig(self.roll_s.text_id, text=f"{s:02d}")
            self.roll_s.current_val = f"{s:02d}"

            self.run_countdown()

    def toggle_pause(self):
        if self.paused:
            self.paused = False
            self.btn_pause.update_text("PAUSE")
            self.run_countdown()
        else:
            self.paused = True
            self.btn_pause.update_text("RESUME")

    def reset_timer(self):
        self.running = False
        self.timer_frame.pack_forget()
        self.setup_frame.pack(expand=True, fill='both')

    def run_countdown(self):
        if self.running and not self.paused:
            if self.total_seconds > 0:
                self.total_seconds -= 1
                h, r = divmod(self.total_seconds, 3600)
                m, s = divmod(r, 60)
                
                self.roll_h.set_value(f"{h:02d}")
                self.roll_m.set_value(f"{m:02d}")
                self.roll_s.set_value(f"{s:02d}")
                
                self.root.after(1000, self.run_countdown)
            else:
                self.running = False
                self.root.attributes('-topmost', True)
                messagebox.showinfo("Timer", "Time's up!")
                self.reset_timer()

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()