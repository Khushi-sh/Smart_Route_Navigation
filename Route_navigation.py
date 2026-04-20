"""
INDIA ROUTE NAVIGATION - MAP SHIFTED DOWN
Better visibility, centered layout
"""

import tkinter as tk
from tkinter import ttk, messagebox
from collections import deque
import math

class Location:
    def __init__(self, name, x, y):
        self.name = name
        self.x = x
        self.y = y
        self.connections = []

class NavigationSystem:
    def __init__(self):
        self.locations = {}
        self.animation_id = None
    
    def add_city(self, name, x, y):
        self.locations[name] = Location(name, x, y)
    
    def add_route(self, from_city, to_city):
        if from_city in self.locations and to_city in self.locations:
            self.locations[from_city].connections.append(to_city)
            self.locations[to_city].connections.append(from_city)
            return True
        return False
    
    def bfs_find_path(self, start, end):
        if start not in self.locations or end not in self.locations:
            return None
        
        visited = set()
        queue = deque([(start, [start])])
        
        while queue:
            current, path = queue.popleft()
            if current == end:
                return path
            if current in visited:
                continue
            visited.add(current)
            for neighbor in self.locations[current].connections:
                if neighbor not in visited:
                    queue.append((neighbor, path + [neighbor]))
        return None
    
    def dfs_find_path(self, start, end, max_depth=15):
        if start not in self.locations or end not in self.locations:
            return None
        
        visited = set()
        
        def dfs(current, path, depth):
            if depth > max_depth:
                return None
            if current == end:
                return path
            visited.add(current)
            for neighbor in self.locations[current].connections:
                if neighbor not in visited:
                    result = dfs(neighbor, path + [neighbor], depth + 1)
                    if result:
                        return result
            visited.remove(current)
            return None
        
        return dfs(start, [start], 0)
    
    def calculate_distance(self, path):
        total = 0
        for i in range(len(path) - 1):
            city1 = self.locations[path[i]]
            city2 = self.locations[path[i + 1]]
            dist = math.sqrt((city1.x - city2.x)**2 + (city1.y - city2.y)**2)
            total += dist
        return total

class NavigationApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(" INDIA ROUTE NAVIGATION - BFS vs DFS")
        self.root.geometry("1600x980")
        self.root.configure(bg='#eef2f3')
        
        self.nav = NavigationSystem()
        self.current_path = []
        self.current_path_index = 0
        self.car_object = None
        self.car_animation_id = None
        self.selected_start = None
        self.selected_end = None
        self.car_pos = None
        
        self.setup_gui()
        self.create_india_map()
        self.root.mainloop()
    
    def setup_gui(self):
        # Header - Smaller height
        header = tk.Frame(self.root, bg='#2c3e50', height=60)
        header.pack(fill=tk.X)
        
        tk.Label(header, text=" INDIA ROUTE NAVIGATION SYSTEM - BFS vs DFS ", 
                font=('Arial', 20, 'bold'), bg='#2c3e50', fg='#f1c40f').pack(pady=12)
        
        # Left Panel
        control_panel = tk.Frame(self.root, bg='#ffffff', relief=tk.RAISED, bd=2, width=350)
        control_panel.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)
        
        tk.Label(control_panel, text="🎮 NAVIGATION CONTROLS", 
                font=('Arial', 18, 'bold'), bg='#ffffff', fg='#2c3e50').pack(pady=15)
        
        # Start City
        start_frame = tk.LabelFrame(control_panel, text="🚩 START CITY", 
                                    font=('Arial', 13, 'bold'), bg='#ffffff', fg='#27ae60')
        start_frame.pack(fill=tk.X, padx=15, pady=10)
        
        self.start_var = tk.StringVar()
        self.start_combo = ttk.Combobox(start_frame, textvariable=self.start_var, 
                                        values=[], state='readonly', width=30,
                                        font=('Arial', 12))
        self.start_combo.pack(padx=15, pady=10)
        self.start_combo.bind('<<ComboboxSelected>>', self.on_start_selected)
        
        # Destination
        end_frame = tk.LabelFrame(control_panel, text="🏁 DESTINATION", 
                                  font=('Arial', 13, 'bold'), bg='#ffffff', fg='#e74c3c')
        end_frame.pack(fill=tk.X, padx=15, pady=10)
        
        self.end_var = tk.StringVar()
        self.end_combo = ttk.Combobox(end_frame, textvariable=self.end_var, 
                                      values=[], state='readonly', width=30,
                                      font=('Arial', 12))
        self.end_combo.pack(padx=15, pady=10)
        self.end_combo.bind('<<ComboboxSelected>>', self.on_end_selected)
        
        # Algorithm Selection
        algo_frame = tk.LabelFrame(control_panel, text="🎯 SELECT ALGORITHM", 
                                   font=('Arial', 13, 'bold'), bg='#ffffff', fg='#2980b9')
        algo_frame.pack(fill=tk.X, padx=15, pady=10)
        
        self.algo_var = tk.StringVar(value="bfs")
        
        tk.Radiobutton(algo_frame, text="🔍 BFS (Breadth First Search) - Shortest Path", 
                      variable=self.algo_var, value="bfs",
                      bg='#ffffff', font=('Arial', 12)).pack(anchor='w', padx=20, pady=8)
        
        tk.Radiobutton(algo_frame, text="🌲 DFS (Depth First Search) - Any Path", 
                      variable=self.algo_var, value="dfs",
                      bg='#ffffff', font=('Arial', 12)).pack(anchor='w', padx=20, pady=8)
        
        # Buttons
        btn_frame = tk.Frame(control_panel, bg='#ffffff')
        btn_frame.pack(fill=tk.X, padx=15, pady=15)
        
        self.find_btn = tk.Button(btn_frame, text="🔍 FIND ROUTE", command=self.find_route,
                                  bg='#ff5722', fg='white', font=('Arial', 14, 'bold'),
                                  height=2, state='disabled')
        self.find_btn.pack(fill=tk.X, pady=5)
        
        self.start_btn = tk.Button(btn_frame, text="🚗 START JOURNEY", command=self.start_navigation,
                                   bg='#27ae60', fg='white', font=('Arial', 14, 'bold'),
                                   height=2, state='disabled')
        self.start_btn.pack(fill=tk.X, pady=5)
        
        self.stop_btn = tk.Button(btn_frame, text="⏹️ STOP JOURNEY", command=self.stop_navigation,
                                  bg='#e74c3c', fg='white', font=('Arial', 12, 'bold'),
                                  height=1)
        self.stop_btn.pack(fill=tk.X, pady=5)
        
        self.reset_btn = tk.Button(btn_frame, text="🔄 RESET MAP", command=self.reset_map,
                                   bg='#3498db', fg='white', font=('Arial', 12, 'bold'),
                                   height=1)
        self.reset_btn.pack(fill=tk.X, pady=5)
        
        # Info
        info_frame = tk.LabelFrame(control_panel, text="📊 JOURNEY INFO", 
                                   font=('Arial', 13, 'bold'), bg='#ffffff', fg='#8e44ad')
        info_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        self.info_text = tk.Text(info_frame, height=14, width=35, 
                                 bg='#fffef7', fg='#2c3e50', font=('Arial', 10, 'bold'))
        self.info_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Status
        self.status_label = tk.Label(self.root, text="✅ READY | Click on map or select from dropdown", 
                                     font=('Arial', 12, 'bold'), bg='#2c3e50', fg='#f1c40f')
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Map Canvas - SHIFTED DOWN (extra padding at top)
        self.map_frame = tk.Frame(self.root, bg='#ffffff', relief=tk.RAISED, bd=3)
        self.map_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.canvas = tk.Canvas(self.map_frame, bg='#d4e6f1', width=1300, height=860,
                                cursor='hand2', highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.canvas.bind('<Button-1>', self.on_map_click)
    
    def create_india_map(self):
        """EXPANDED India map - cities placed with extra space at top"""
        
        # Y coordinates shifted DOWN by +40 pixels
        cities = [
            # NORTH INDIA (y increased by 40)
            ("Srinagar", 500, 140),
            ("Leh", 580, 150),
            ("Shimla", 540, 200),
            ("Chandigarh", 570, 220),
            ("Dehradun", 580, 210),
            ("Amritsar", 490, 230),
            
            # RAJASTHAN & NORTH-WEST
            ("Jaipur", 540, 320),
            ("Jodhpur", 450, 330),
            ("Udaipur", 480, 360),
            ("Bikaner", 470, 280),
            
            # CENTRAL-NORTH
            ("Delhi", 600, 280),
            ("Lucknow", 720, 320),
            ("Agra", 630, 310),
            ("Kanpur", 700, 340),
            ("Varanasi", 780, 350),
            ("Allahabad", 740, 370),
            ("Gwalior", 650, 370),
            
            # MADHYA PRADESH
            ("Bhopal", 640, 460),
            ("Indore", 570, 450),
            ("Jabalpur", 710, 460),
            ("Ujjain", 600, 440),
            
            # GUJARAT & WEST
            ("Ahmedabad", 510, 460),
            ("Vadodara", 530, 470),
            ("Surat", 550, 510),
            ("Rajkot", 480, 490),
            ("Jamnagar", 460, 500),
            
            # MAHARASHTRA
            ("Mumbai", 550, 580),
            ("Pune", 600, 590),
            ("Nashik", 570, 540),
            ("Nagpur", 700, 530),
            ("Aurangabad", 610, 550),
            ("Kolhapur", 560, 630),
            
            # EAST INDIA
            ("Patna", 800, 400),
            ("Ranchi", 820, 450),
            ("Kolkata", 960, 480),
            ("Bhubaneswar", 950, 570),
            ("Guwahati", 1020, 360),
            ("Shillong", 1040, 370),
            ("Dibrugarh", 1080, 360),
            
            # TELANGANA & ANDHRA
            ("Hyderabad", 740, 630),
            ("Vijayawada", 840, 650),
            ("Visakhapatnam", 910, 580),
            ("Warangal", 780, 610),
            
            # KARNATAKA
            ("Bangalore", 730, 740),
            ("Mysore", 690, 770),
            ("Mangalore", 660, 770),
            ("Hubli", 650, 690),
            
            # TAMIL NADU
            ("Chennai", 900, 720),
            ("Coimbatore", 780, 780),
            ("Madurai", 840, 810),
            ("Salem", 810, 760),
            
            # KERALA
            ("Kochi", 770, 830),
            ("Thiruvananthapuram", 770, 900),
            ("Kozhikode", 750, 810),
            
            # NORTHEAST
            ("Imphal", 1060, 400),
            ("Aizawl", 1050, 420),
        ]
        
        for name, x, y in cities:
            self.nav.add_city(name, x, y)
        
        # All routes (same as before)
        routes = [
            ("Srinagar", "Shimla"),
            ("Shimla", "Chandigarh"),
            ("Chandigarh", "Delhi"),
            ("Delhi", "Agra"),
            ("Agra", "Gwalior"),
            ("Gwalior", "Bhopal"),
            ("Bhopal", "Nagpur"),
            ("Nagpur", "Hyderabad"),
            ("Hyderabad", "Bangalore"),
            ("Bangalore", "Coimbatore"),
            ("Coimbatore", "Kochi"),
            ("Kochi", "Thiruvananthapuram"),
            
            ("Mumbai", "Pune"),
            ("Pune", "Bangalore"),
            ("Bangalore", "Mysore"),
            ("Mysore", "Kochi"),
            
            ("Kolkata", "Bhubaneswar"),
            ("Bhubaneswar", "Visakhapatnam"),
            ("Visakhapatnam", "Vijayawada"),
            ("Vijayawada", "Chennai"),
            ("Chennai", "Madurai"),
            ("Madurai", "Kochi"),
            
            ("Delhi", "Jaipur"),
            ("Jaipur", "Ahmedabad"),
            ("Ahmedabad", "Surat"),
            ("Surat", "Mumbai"),
            
            ("Delhi", "Lucknow"),
            ("Lucknow", "Varanasi"),
            ("Varanasi", "Patna"),
            ("Patna", "Kolkata"),
            
            ("Mumbai", "Pune"),
            ("Pune", "Hyderabad"),
            ("Hyderabad", "Chennai"),
            
            ("Kolkata", "Bhubaneswar"),
            ("Bhubaneswar", "Visakhapatnam"),
            ("Visakhapatnam", "Chennai"),
            
            ("Kolkata", "Guwahati"),
            ("Guwahati", "Shillong"),
            ("Guwahati", "Imphal"),
            
            ("Delhi", "Chandigarh"),
            ("Delhi", "Dehradun"),
            ("Jaipur", "Jodhpur"),
            ("Jaipur", "Udaipur"),
            ("Udaipur", "Ahmedabad"),
            ("Lucknow", "Kanpur"),
            ("Kanpur", "Allahabad"),
            ("Allahabad", "Varanasi"),
            ("Varanasi", "Ranchi"),
            ("Ranchi", "Kolkata"),
            ("Patna", "Ranchi"),
            ("Bhopal", "Indore"),
            ("Indore", "Ahmedabad"),
            ("Nagpur", "Raipur"),
            ("Ahmedabad", "Vadodara"),
            ("Vadodara", "Surat"),
            ("Bangalore", "Chennai"),
            ("Hyderabad", "Vijayawada"),
            ("Vijayawada", "Visakhapatnam"),
            ("Pune", "Nashik"),
            ("Nashik", "Mumbai"),
            ("Amritsar", "Chandigarh"),
            ("Amritsar", "Delhi"),
            ("Jodhpur", "Bikaner"),
            ("Jabalpur", "Bhopal"),
            ("Jabalpur", "Nagpur"),
        ]
        
        for from_city, to_city in routes:
            self.nav.add_route(from_city, to_city)
        
        # Update dropdown
        cities_list = sorted(list(self.nav.locations.keys()))
        self.start_combo['values'] = cities_list
        self.end_combo['values'] = cities_list
        
        self.draw_map()
    
    def draw_map(self, highlight_path=None):
        self.canvas.delete("all")
        
        # India outline - SHIFTED DOWN (y coordinates increased by 40)
        self.canvas.create_rectangle(320, 90, 1150, 940, fill='#c8e6c9', outline='#66bb6a', width=5)
        
        # Map Title - shifted down
        self.canvas.create_text(735, 65, text=" INDIA MAP ", 
                                font=('Arial', 24, 'bold'), fill='#1a237e')
        
        # Draw all routes
        drawn_edges = set()
        for city_name, city in self.nav.locations.items():
            for neighbor in city.connections:
                edge = tuple(sorted([city_name, neighbor]))
                if edge not in drawn_edges:
                    neighbor_city = self.nav.locations[neighbor]
                    self.canvas.create_line(city.x, city.y, neighbor_city.x, neighbor_city.y,
                                           fill='#aab7c4', width=5, smooth=True)
                    self.canvas.create_line(city.x, city.y, neighbor_city.x, neighbor_city.y,
                                           fill='#d5d8dc', width=2, smooth=True)
                    drawn_edges.add(edge)
        
        # Highlight selected path
        if highlight_path:
            for i in range(len(highlight_path) - 1):
                city1 = self.nav.locations[highlight_path[i]]
                city2 = self.nav.locations[highlight_path[i + 1]]
                self.canvas.create_line(city1.x, city1.y, city2.x, city2.y,
                                       fill='#f9e547', width=16, smooth=True)
                self.canvas.create_line(city1.x, city1.y, city2.x, city2.y,
                                       fill='#f39c12', width=8, smooth=True)
                self.draw_arrow(city1.x, city1.y, city2.x, city2.y)
        
        # Draw all cities
        for name, city in self.nav.locations.items():
            if name == self.selected_start:
                color = '#2ecc71'
                border = '#27ae60'
                size = 20
            elif name == self.selected_end:
                color = '#e74c3c'
                border = '#c0392b'
                size = 20
            else:
                color = '#3498db'
                border = '#2980b9'
                size = 15
            
            # Glow for selected
            if name == self.selected_start or name == self.selected_end:
                self.canvas.create_oval(city.x-size-10, city.y-size-10, 
                                       city.x+size+10, city.y+size+10,
                                       fill='', outline='#f1c40f', width=4)
            
            # City circle
            self.canvas.create_oval(city.x-size, city.y-size, 
                                   city.x+size, city.y+size,
                                   fill=color, outline=border, width=3)
            
            # City name
            self.canvas.create_text(city.x, city.y-size-14, text=name,
                                   font=('Arial', 9, 'bold'), fill='#1a5276')
            
            # Small dot
            self.canvas.create_oval(city.x-4, city.y-4, city.x+4, city.y+4,
                                   fill='white', outline='white')
        
        # Draw car
        if hasattr(self, 'car_pos') and self.car_pos:
            x, y = self.car_pos
            self.canvas.create_oval(x-25, y-25, x+25, y+25, fill='', outline='#f1c40f', width=5)
            self.car_object = self.canvas.create_text(x, y, text="🚗", font=('Arial', 40, 'bold'))
    
    def draw_arrow(self, x1, y1, x2, y2):
        angle = math.atan2(y2 - y1, x2 - x1)
        arrow_x = x2 - 32 * math.cos(angle)
        arrow_y = y2 - 32 * math.sin(angle)
        
        left_x = arrow_x - 14 * math.cos(angle - math.pi/6)
        left_y = arrow_y - 14 * math.sin(angle - math.pi/6)
        right_x = arrow_x - 14 * math.cos(angle + math.pi/6)
        right_y = arrow_y - 14 * math.sin(angle + math.pi/6)
        
        self.canvas.create_polygon(arrow_x, arrow_y, left_x, left_y, right_x, right_y,
                                  fill='#f39c12', outline='#e67e22', width=3)
    
    def on_map_click(self, event):
        min_dist = 35
        nearest = None
        
        for name, city in self.nav.locations.items():
            dist = math.sqrt((event.x - city.x)**2 + (event.y - city.y)**2)
            if dist < min_dist:
                min_dist = dist
                nearest = name
        
        if nearest:
            if not self.selected_start:
                self.selected_start = nearest
                self.start_var.set(nearest)
                self.status_label.config(text=f"✅ START: {nearest}", fg='#2ecc71')
            elif not self.selected_end and nearest != self.selected_start:
                self.selected_end = nearest
                self.end_var.set(nearest)
                self.status_label.config(text=f"✅ DESTINATION: {nearest}", fg='#e74c3c')
            else:
                self.selected_start = nearest
                self.selected_end = None
                self.start_var.set(nearest)
                self.end_var.set('')
                self.status_label.config(text=f"✅ START CHANGED: {nearest}", fg='#2ecc71')
            
            self.update_button_states()
            self.draw_map()
    
    def on_start_selected(self, event):
        self.selected_start = self.start_var.get()
        self.draw_map()
        self.update_button_states()
    
    def on_end_selected(self, event):
        self.selected_end = self.end_var.get()
        self.draw_map()
        self.update_button_states()
    
    def update_button_states(self):
        if self.selected_start and self.selected_end:
            self.find_btn.config(state='normal', bg='#ff5722')
        else:
            self.find_btn.config(state='disabled', bg='#cccccc')
            self.start_btn.config(state='disabled', bg='#cccccc')
    
    def find_route(self):
        if not self.selected_start or not self.selected_end:
            messagebox.showerror("Error", "Select start and destination!")
            return
        
        algo = self.algo_var.get()
        
        if algo == "bfs":
            path = self.nav.bfs_find_path(self.selected_start, self.selected_end)
            self.display_route_info(path, "BFS (Breadth First Search)", algo)
        else:
            path = self.nav.dfs_find_path(self.selected_start, self.selected_end)
            self.display_route_info(path, "DFS (Depth First Search)", algo)
        
        if path:
            self.current_path = path
            self.draw_map(highlight_path=path)
            self.start_btn.config(state='normal', bg='#27ae60')
            self.status_label.config(text=f"✅ ROUTE FOUND using {algo.upper()}! Click START JOURNEY", fg='#f1c40f')
        else:
            messagebox.showwarning("No Route", "No route found between these cities!")
    
    def display_route_info(self, path, algo_name, algo_type):
        self.info_text.delete(1.0, tk.END)
        
        if not path:
            self.info_text.insert(tk.END, "❌ NO ROUTE FOUND!")
            return
        
        distance = self.nav.calculate_distance(path)
        
        self.info_text.insert(tk.END, "="*35 + "\n")
        self.info_text.insert(tk.END, "🗺️ ROUTE DETAILS\n")
        self.info_text.insert(tk.END, "="*35 + "\n\n")
        self.info_text.insert(tk.END, f"Algorithm: {algo_name}\n")
        self.info_text.insert(tk.END, f"Total Cities: {len(path)}\n")
        self.info_text.insert(tk.END, f"Distance: {distance:.0f} km\n")
        self.info_text.insert(tk.END, f"Time: {distance*2:.0f} min\n\n")
        self.info_text.insert(tk.END, "📍 ROUTE:\n")
        self.info_text.insert(tk.END, "-"*35 + "\n")
        
        for i, city in enumerate(path, 1):
            arrow = " ↓ " if i < len(path) else ""
            self.info_text.insert(tk.END, f"{i:2}. {city}{arrow}\n")
        
        self.info_text.insert(tk.END, "\n" + "="*35 + "\n")
        
        if algo_type == "bfs":
            self.info_text.insert(tk.END, "🔍 BFS - Shortest path (fewest cities)\n")
        else:
            self.info_text.insert(tk.END, "🌲 DFS - Path found (not necessarily shortest)\n")
    
    def start_navigation(self):
        if not self.current_path:
            messagebox.showerror("Error", "Find route first!")
            return
        
        self.stop_navigation()
        self.current_path_index = 0
        self.animate_car()
        self.start_btn.config(state='disabled', bg='#cccccc')
        self.status_label.config(text="🚗 JOURNEY STARTED! Car is moving...", fg='#f1c40f')
    
    def animate_car(self):
        if self.current_path_index >= len(self.current_path) - 1:
            self.show_destination_reached()
            self.start_btn.config(state='normal', bg='#27ae60')
            return
        
        start = self.nav.locations[self.current_path[self.current_path_index]]
        end = self.nav.locations[self.current_path[self.current_path_index + 1]]
        self.move_car_step(start.x, start.y, end.x, end.y, 0)
    
    def move_car_step(self, x1, y1, x2, y2, step):
        if step > 100:
            self.current_path_index += 1
            self.animate_car()
            return
        
        t = step / 100
        current_x = x1 + (x2 - x1) * t
        current_y = y1 + (y2 - y1) * t
        
        if self.car_object:
            self.canvas.delete(self.car_object)
        
        self.car_pos = (current_x, current_y)
        self.car_object = self.canvas.create_text(current_x, current_y, text="🚗", font=('Arial', 42, 'bold'))
        
        if step == 0:
            from_city = self.current_path[self.current_path_index]
            to_city = self.current_path[self.current_path_index + 1]
            self.status_label.config(text=f"🚗 MOVING: {from_city} → {to_city}", fg='#f1c40f')
        
        self.car_animation_id = self.root.after(10, self.move_car_step, x1, y1, x2, y2, step + 2)
    
    def show_destination_reached(self):
        dest = self.current_path[-1]
        distance = self.nav.calculate_distance(self.current_path)
        algo = self.algo_var.get()
        
        self.status_label.config(text=f"🎉 DESTINATION REACHED! Welcome to {dest} 🎉", fg='#2ecc71')
        
        messagebox.showinfo(
            "🎉 Journey Complete! 🎉",
            f"✅ You have reached {dest}!\n\n"
            f"📊 Journey Statistics:\n"
            f"• Algorithm Used: {algo.upper()}\n"
            f"• Total Distance: {distance:.0f} km\n"
            f"• Total Time: {distance*2:.0f} minutes\n"
            f"• Cities Visited: {len(self.current_path)}\n\n"
            f"🚗 Thank you for using India Route Navigation!"
        )
        
        if self.car_object:
            self.canvas.delete(self.car_object)
        self.car_pos = None
        self.draw_map(highlight_path=self.current_path)
    
    def stop_navigation(self):
        if self.car_animation_id:
            self.root.after_cancel(self.car_animation_id)
            self.car_animation_id = None
        if self.car_object:
            self.canvas.delete(self.car_object)
            self.car_object = None
        self.status_label.config(text="⏹️ Navigation stopped", fg='#f1c40f')
        self.start_btn.config(state='normal', bg='#27ae60')
    
    def reset_map(self):
        self.stop_navigation()
        self.selected_start = None
        self.selected_end = None
        self.current_path = []
        self.start_var.set('')
        self.end_var.set('')
        self.info_text.delete(1.0, tk.END)
        self.draw_map()
        self.find_btn.config(state='disabled', bg='#cccccc')
        self.start_btn.config(state='disabled', bg='#cccccc')
        self.status_label.config(text="✅ MAP RESET | Select cities to begin", fg='#f1c40f')

if __name__ == "__main__":
    app = NavigationApp()