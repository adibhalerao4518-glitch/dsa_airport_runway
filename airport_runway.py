"""
AIRPORT RUNWAY — DSA Priority Queue Game
Based on Game 10, page 11 of Activitys_4.pdf.

Run:
    python airport_runway.py

Uses only Python's standard library (Tkinter, heapq, random, math).
"""

import tkinter as tk
from tkinter import messagebox
import heapq
import random
import math
import time


class Plane:
    def __init__(self, number, fuel, emergency=False):
        self.number = number
        self.fuel = fuel
        self.emergency = emergency
        self.x = random.randint(90, 440)
        self.y = random.randint(115, 245)
        self.phase = random.random() * math.tau
        self.color = random.choice(["#ff9f43", "#2ecc71", "#a66cff", "#00bcd4", "#f368e0"])
        self.landed = False

    @property
    def label(self):
        tag = "EMERGENCY" if self.emergency else ("LOW FUEL" if self.fuel <= 30 else "NORMAL")
        return f"Plane {self.number}  |  {self.fuel}% fuel  |  {tag}"


class AirportRunwayGame:
    WIDTH = 900
    HEIGHT = 610

    def __init__(self, root):
        self.root = root
        self.root.title("Airport Runway — Priority Queue Challenge")
        self.root.geometry("1000x720")
        self.root.minsize(900, 650)
        self.root.configure(bg="#10243a")

        self.planes = []
        self.next_number = 1
        self.lives = 3
        self.score = 0
        self.correct = 0
        self.wrong = 0
        self.crashed = 0
        self.selected = None
        self.running = False
        self.paused = False
        self.last_tick = time.time()
        self.last_arrival = time.time()
        self.arrival_interval = 9
        self.landing_animation = None
        self.heap_view = []

        self.build_ui()
        self.show_home()
        self.animate()

    def build_ui(self):
        header = tk.Frame(self.root, bg="#10243a")
        header.pack(fill="x", padx=18, pady=(12, 5))
        tk.Label(header, text="✈  AIRPORT RUNWAY", font=("Arial", 25, "bold"),
                 fg="white", bg="#10243a").pack(side="left")
        tk.Label(header, text="DSA GAME  •  PRIORITY QUEUE (MIN-HEAP)",
                 font=("Arial", 10, "bold"), fg="#8bd3ff", bg="#10243a").pack(side="right", pady=10)

        self.status = tk.Label(self.root, text="Control the sky. Land the most critical plane first.",
                               font=("Arial", 11), fg="#d8e8f5", bg="#10243a")
        self.status.pack(pady=(0, 8))

        main = tk.Frame(self.root, bg="#10243a")
        main.pack(fill="both", expand=True, padx=18, pady=5)

        self.canvas = tk.Canvas(main, width=620, height=430, bg="#78d4f5",
                                highlightthickness=3, highlightbackground="#e7f4ff")
        self.canvas.pack(side="left", fill="both", expand=True)

        side = tk.Frame(main, bg="#f5f7fb", width=300, padx=12, pady=12)
        side.pack(side="right", fill="y", padx=(12, 0))
        side.pack_propagate(False)

        tk.Label(side, text="PRIORITY QUEUE", font=("Arial", 15, "bold"),
                 bg="#f5f7fb", fg="#17324d").pack(anchor="w")
        tk.Label(side, text="Top = plane that must land next", font=("Arial", 9),
                 bg="#f5f7fb", fg="#536779").pack(anchor="w", pady=(0, 7))

        self.heap_list = tk.Listbox(side, height=9, font=("Consolas", 10),
                                    activestyle="none", bg="white", fg="#172b40",
                                    selectbackground="#b7e6ff", relief="flat",
                                    highlightthickness=1, highlightbackground="#cbd8e4")
        self.heap_list.pack(fill="x")
        self.heap_list.bind("<<ListboxSelect>>", self.select_from_list)

        self.priority_label = tk.Label(side, text="Priority rule:\n1. Emergency first\n2. Lowest fuel next",
                                       justify="left", font=("Arial", 10, "bold"),
                                       bg="#e5f2ff", fg="#17324d", padx=8, pady=8)
        self.priority_label.pack(fill="x", pady=9)

        self.stats = tk.Label(side, text="", justify="left", font=("Arial", 10, "bold"),
                              bg="#f5f7fb", fg="#17324d")
        self.stats.pack(anchor="w", pady=4)

        tk.Label(side, text="SELECT A PLANE", font=("Arial", 10, "bold"),
                 bg="#f5f7fb", fg="#17324d").pack(anchor="w", pady=(10, 3))
        self.selected_label = tk.Label(side, text="No plane selected", bg="white",
                                       fg="#536779", anchor="w", padx=8, pady=8,
                                       wraplength=255)
        self.selected_label.pack(fill="x")

        self.land_btn = tk.Button(side, text="🛬  LAND SELECTED PLANE", command=self.land_selected,
                                  font=("Arial", 11, "bold"), bg="#18a66a", fg="white",
                                  activebackground="#128653", relief="flat", pady=10,
                                  state="disabled")
        self.land_btn.pack(fill="x", pady=(10, 5))

        controls = tk.Frame(side, bg="#f5f7fb")
        controls.pack(fill="x")
        self.start_btn = tk.Button(controls, text="▶ Start Game", command=self.start_game,
                                   bg="#2369bd", fg="white", font=("Arial", 10, "bold"),
                                   relief="flat", padx=8, pady=7)
        self.start_btn.pack(side="left", fill="x", expand=True, padx=(0, 4))
        self.pause_btn = tk.Button(controls, text="Ⅱ Pause", command=self.toggle_pause,
                                   bg="#52677c", fg="white", font=("Arial", 10, "bold"),
                                   relief="flat", padx=8, pady=7, state="disabled")
        self.pause_btn.pack(side="left", fill="x", expand=True, padx=(4, 0))

        self.new_btn = tk.Button(side, text="＋ Add New Plane", command=self.add_plane,
                                 bg="#e5a12b", fg="#172b40", font=("Arial", 10, "bold"),
                                 relief="flat", pady=7, state="disabled")
        self.new_btn.pack(fill="x", pady=(8, 0))

        footer = tk.Label(self.root,
                          text="Rule: Emergency planes have highest priority. Otherwise, the plane with the lowest fuel lands first.",
                          font=("Arial", 9), fg="#c7d8e7", bg="#10243a")
        footer.pack(pady=(5, 10))

    def show_home(self):
        self.canvas.delete("all")
        self.draw_sky()
        self.draw_runway()
        self.canvas.create_text(310, 105, text="AIRPORT RUNWAY", fill="#12324d",
                                font=("Arial", 27, "bold"))
        self.canvas.create_text(310, 155, text="You are the air traffic controller!",
                                fill="#173b56", font=("Arial", 16, "bold"))
        self.canvas.create_text(310, 195, text="Choose the correct plane using a PRIORITY QUEUE.",
                                fill="#173b56", font=("Arial", 12))
        self.canvas.create_text(310, 235, text="Emergency  →  Lowest fuel  →  Normal",
                                fill="#b32636", font=("Arial", 14, "bold"))
        self.canvas.create_text(310, 285, text="Press  START GAME  to begin",
                                fill="#12324d", font=("Arial", 15, "bold"))
        self.refresh_side()

    def draw_sky(self):
        self.canvas.create_rectangle(0, 0, 620, 430, fill="#78d4f5", outline="")
        for x, y in [(80, 65), (255, 45), (470, 80), (530, 175)]:
            self.draw_cloud(x, y)

    def draw_cloud(self, x, y):
        for dx, dy, r in [(-18, 5, 15), (0, 0, 20), (20, 7, 14)]:
            self.canvas.create_oval(x+dx-r, y+dy-r, x+dx+r, y+dy+r,
                                    fill="white", outline="")

    def draw_runway(self):
        self.canvas.create_rectangle(0, 315, 620, 430, fill="#3e4b5b", outline="")
        self.canvas.create_rectangle(0, 315, 620, 328, fill="#32b66d", outline="")
        for x in range(20, 620, 65):
            self.canvas.create_rectangle(x, 365, x+38, 371, fill="white", outline="")
        for x in range(12, 620, 42):
            self.canvas.create_oval(x, 337, x+6, 343, fill="#ffd34e", outline="")
            self.canvas.create_oval(x, 402, x+6, 408, fill="#ffd34e", outline="")
        self.canvas.create_rectangle(15, 215, 68, 315, fill="#e9f3ff", outline="#315a79", width=3)
        self.canvas.create_polygon(8, 218, 41, 193, 75, 218, fill="#e85d5d", outline="#315a79", width=2)
        self.canvas.create_text(42, 268, text="ATC", fill="#23445e", font=("Arial", 12, "bold"))

    def start_game(self):
        if self.running:
            return
        self.reset_game()
        self.running = True
        self.paused = False
        self.start_btn.config(text="↻ Restart", command=self.restart_game)
        self.pause_btn.config(state="normal", text="Ⅱ Pause")
        self.new_btn.config(state="normal")
        self.status.config(text="Game started! Select the plane with the highest priority, then press LAND.")
        for fuel, emergency in [(25, False), (60, False), (85, False), (72, True)]:
            self.create_plane(fuel, emergency)
        self.last_tick = time.time()
        self.last_arrival = time.time()
        self.refresh_all()

    def reset_game(self):
        self.planes.clear()
        self.next_number = 1
        self.lives = 3
        self.score = self.correct = self.wrong = self.crashed = 0
        self.selected = None
        self.landing_animation = None
        self.last_tick = time.time()
        self.last_arrival = time.time()

    def restart_game(self):
        self.running = False
        self.start_btn.config(text="▶ Start Game", command=self.start_game)
        self.pause_btn.config(state="disabled")
        self.new_btn.config(state="disabled")
        self.show_home()
        self.start_game()

    def create_plane(self, fuel=None, emergency=None):
        if fuel is None:
            fuel = random.randint(35, 100)
        if emergency is None:
            emergency = random.random() < 0.18
        p = Plane(self.next_number, fuel, emergency)
        self.next_number += 1
        self.planes.append(p)
        self.selected = p
        self.refresh_all()
        return p

    def add_plane(self):
        if self.running and len(self.planes) < 9:
            self.create_plane()
            self.status.config(text="New plane entered the sky and was INSERTED into the priority queue.")
        elif len(self.planes) >= 9:
            self.status.config(text="Sky is busy! Land a plane before adding another.")

    def priority_key(self, p):
        # Min-heap: emergencies first; among same emergency status, lower fuel first.
        return (0 if p.emergency else 1, p.fuel, p.number)

    def build_heap(self):
        self.heap_view = [(self.priority_key(p), p) for p in self.planes]
        heapq.heapify(self.heap_view)
        return self.heap_view

    def select_from_list(self, _event=None):
        selection = self.heap_list.curselection()
        if not selection:
            return
        index = selection[0]
        ordered = sorted(self.planes, key=self.priority_key)
        if index < len(ordered):
            self.selected = ordered[index]
            self.update_selected_label()

    def select_plane_canvas(self, event):
        if not self.running or self.paused:
            return
        nearest = None
        best = 34
        for p in self.planes:
            d = math.hypot(event.x-p.x, event.y-p.y)
            if d < best:
                nearest, best = p, d
        if nearest:
            self.selected = nearest
            self.refresh_side()

    def land_selected(self):
        if not self.running or self.paused or self.selected not in self.planes:
            return
        if not self.planes:
            return
        correct_plane = min(self.planes, key=self.priority_key)
        chosen = self.selected
        if chosen is correct_plane:
            self.correct += 1
            self.score += 100
            self.planes.remove(chosen)
            self.selected = None
            self.status.config(text=f"Correct! Plane {chosen.number} landed safely. +100 points.")
            self.landing_animation = {"x": chosen.x, "y": chosen.y, "step": 0}
        else:
            self.wrong += 1
            self.lives -= 1
            self.status.config(text=f"Wrong choice! Plane {chosen.number} was not the heap's top priority. A life was lost.")
            self.selected = None
        self.refresh_all()
        if self.lives <= 0:
            self.end_game(False)
        elif not self.planes and self.correct >= 10:
            self.end_game(True)

    def toggle_pause(self):
        if not self.running:
            return
        self.paused = not self.paused
        self.pause_btn.config(text="▶ Resume" if self.paused else "Ⅱ Pause")
        self.status.config(text="Game paused." if self.paused else "Game resumed.")
        self.last_tick = time.time()
        self.last_arrival = time.time()

    def tick(self):
        if not self.running or self.paused:
            return
        now = time.time()
        if now - self.last_tick >= 1:
            self.last_tick = now
            crashed_now = []
            for p in list(self.planes):
                p.fuel -= 1
                if p.fuel <= 0:
                    crashed_now.append(p)
            for p in crashed_now:
                self.planes.remove(p)
                self.crashed += 1
                self.lives -= 1
                if self.selected is p:
                    self.selected = None
                self.status.config(text=f"CRASH! Plane {p.number} ran out of fuel while waiting. Life lost.")
            if self.lives <= 0:
                self.refresh_all()
                self.end_game(False)
                return
            # Planes arrive over time.
            if now - self.last_arrival >= self.arrival_interval and len(self.planes) < 8:
                self.last_arrival = now
                self.create_plane(random.randint(30, 100), random.random() < 0.2)
                self.status.config(text="A new plane has arrived and was inserted into the priority queue.")
            self.refresh_all()

    def refresh_all(self):
        self.refresh_side()
        self.draw_scene()

    def refresh_side(self):
        self.heap_list.delete(0, tk.END)
        ordered = sorted(self.planes, key=self.priority_key)
        for i, p in enumerate(ordered):
            icon = "🚨" if p.emergency else ("⚠" if p.fuel <= 30 else "✈")
            self.heap_list.insert(tk.END, f"{i+1}. {icon} P{p.number}  {p.fuel:3d}%")
            if p is self.selected:
                self.heap_list.selection_set(i)
        self.stats.config(text=f"❤️ Lives: {self.lives}\n⭐ Score: {self.score}\n"
                               f"🛬 Correct landings: {self.correct}\n"
                               f"❌ Wrong choices: {self.wrong}\n"
                               f"💥 Fuel crashes: {self.crashed}\n"
                               f"✈ Planes waiting: {len(self.planes)}")
        self.update_selected_label()
        self.land_btn.config(state="normal" if self.running and self.selected in self.planes else "disabled")

    def update_selected_label(self):
        if self.selected in self.planes:
            p = self.selected
            status = "EMERGENCY" if p.emergency else ("LOW FUEL" if p.fuel <= 30 else "NORMAL")
            self.selected_label.config(text=f"Plane {p.number}  •  Fuel: {p.fuel}%  •  {status}")
        else:
            self.selected_label.config(text="No plane selected")

    def draw_plane(self, p):
        x, y = p.x, p.y
        if p is self.selected:
            self.canvas.create_oval(x-28, y-25, x+28, y+25, outline="#fff200", width=3)
        # Simple airplane illustration made from canvas shapes.
        self.canvas.create_polygon(x-25, y, x-7, y-7, x+20, y-5, x+29, y,
                                   x+20, y+5, x-7, y+7, fill=p.color, outline="#17324d", width=2)
        self.canvas.create_polygon(x-5, y-3, x+4, y-19, x+11, y-18, x+8, y,
                                   x+4, y+18, x-3, y+16, fill=p.color, outline="#17324d", width=1)
        self.canvas.create_polygon(x-18, y-3, x-23, y-14, x-17, y-12, x-8, y,
                                   x-17, y+12, x-23, y+14, fill=p.color, outline="#17324d", width=1)
        if p.emergency:
            self.canvas.create_text(x, y-30, text="🚨 EMERGENCY", fill="#c51f32",
                                    font=("Arial", 9, "bold"))
        self.canvas.create_text(x, y+28, text=f"P{p.number}  {p.fuel}%",
                                fill="#17324d", font=("Arial", 9, "bold"))
        # Fuel bar
        self.canvas.create_rectangle(x-22, y+37, x+22, y+43, fill="#e8edf2", outline="#23445e")
        fill_color = "#dc3545" if p.fuel <= 30 else "#27ae60"
        self.canvas.create_rectangle(x-21, y+38, x-21+42*max(0,p.fuel)/100, y+42,
                                     fill=fill_color, outline="")

    def draw_scene(self):
        self.canvas.delete("all")
        self.draw_sky()
        self.draw_runway()
        if self.running:
            # Planes circle gently in the sky.
            for p in self.planes:
                if not self.paused:
                    p.phase += 0.018
                self.draw_plane(p)
            if self.landing_animation:
                a = self.landing_animation
                self.canvas.create_text(a["x"], a["y"]-18, text="🛬", font=("Arial", 24))
                a["step"] += 1
                if a["step"] > 8:
                    self.landing_animation = None
            self.canvas.create_text(105, 25, text="LIVE AIRSPACE", fill="#17324d",
                                    font=("Arial", 11, "bold"))
            self.canvas.create_text(510, 25, text=f"LIVES: {'♥ '*self.lives}",
                                    fill="#b32636", font=("Arial", 12, "bold"))
            if self.paused:
                self.canvas.create_text(310, 270, text="PAUSED", fill="#17324d",
                                        font=("Arial", 24, "bold"))
        else:
            self.show_home()

    def end_game(self, won):
        self.running = False
        self.pause_btn.config(state="disabled")
        self.new_btn.config(state="disabled")
        self.land_btn.config(state="disabled")
        self.start_btn.config(text="▶ Play Again", command=self.restart_game)
        self.canvas.delete("all")
        self.draw_sky()
        self.draw_runway()
        title = "AIRPORT SAFE!" if won else "GAME OVER"
        color = "#137b4b" if won else "#b32636"
        self.canvas.create_text(310, 120, text=title, fill=color, font=("Arial", 30, "bold"))
        self.canvas.create_text(310, 180, text=f"Score: {self.score}", fill="#17324d",
                                font=("Arial", 19, "bold"))
        self.canvas.create_text(310, 220, text=f"Correct landings: {self.correct}    Wrong choices: {self.wrong}",
                                fill="#17324d", font=("Arial", 13))
        self.canvas.create_text(310, 250, text=f"Fuel crashes: {self.crashed}    Lives left: {self.lives}",
                                fill="#17324d", font=("Arial", 13))
        self.canvas.create_text(310, 300, text="Press PLAY AGAIN to try once more.",
                                fill="#17324d", font=("Arial", 13, "bold"))
        self.status.config(text="You kept the airport safe!" if won else "All lives used. Review the priority queue rule and try again.")
        self.refresh_side()

    def animate(self):
        if self.running:
            self.tick()
            # Move the planes in a small circular pattern.
            for i, p in enumerate(self.planes):
                p.x += math.cos(p.phase) * 0.45
                p.y += math.sin(p.phase) * 0.28
                p.x = max(95, min(585, p.x))
                p.y = max(75, min(275, p.y))
            self.draw_scene()
        self.root.after(100, self.animate)


def main():
    root = tk.Tk()
    game = AirportRunwayGame(root)
    game.canvas.bind("<Button-1>", game.select_plane_canvas)
    root.mainloop()


if __name__ == "__main__":
    main()
