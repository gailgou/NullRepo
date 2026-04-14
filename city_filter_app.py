import tkinter as tk
from tkinter import ttk, messagebox
from city_data import CITIES

class CityFilterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("中国宜居城市筛选系统")
        self.root.geometry("1000x750")
        self.root.resizable(True, True)
        
        self.create_widgets()
        
    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(main_frame, text="中国宜居城市筛选系统", font=("Arial", 20, "bold"))
        title_label.pack(pady=(0, 15))
        
        filter_frame = ttk.LabelFrame(main_frame, text="筛选条件", padding="10")
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        temp_frame = ttk.Frame(filter_frame)
        temp_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(temp_frame, text="气温范围 (°C):", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Label(temp_frame, text="最低:").pack(side=tk.LEFT, padx=(0, 5))
        self.min_temp_entry = ttk.Entry(temp_frame, width=8)
        self.min_temp_entry.pack(side=tk.LEFT, padx=(0, 15))
        
        ttk.Label(temp_frame, text="最高:").pack(side=tk.LEFT, padx=(0, 5))
        self.max_temp_entry = ttk.Entry(temp_frame, width=8)
        self.max_temp_entry.pack(side=tk.LEFT, padx=(0, 15))
        
        air_quality_frame = ttk.Frame(filter_frame)
        air_quality_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(air_quality_frame, text="空气质量:", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Label(air_quality_frame, text="年均优良天数占比 ≥").pack(side=tk.LEFT, padx=(0, 5))
        self.air_quality_entry = ttk.Entry(air_quality_frame, width=8)
        self.air_quality_entry.pack(side=tk.LEFT, padx=(0, 5))
        ttk.Label(air_quality_frame, text="%").pack(side=tk.LEFT)
        
        house_price_frame = ttk.Frame(filter_frame)
        house_price_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(house_price_frame, text="平均房价:", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Label(house_price_frame, text="≤").pack(side=tk.LEFT, padx=(0, 5))
        self.house_price_entry = ttk.Entry(house_price_frame, width=12)
        self.house_price_entry.pack(side=tk.LEFT, padx=(0, 5))
        ttk.Label(house_price_frame, text="元/平方米").pack(side=tk.LEFT)
        
        hospitals_frame = ttk.Frame(filter_frame)
        hospitals_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(hospitals_frame, text="三甲医院:", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Label(hospitals_frame, text="≥").pack(side=tk.LEFT, padx=(0, 5))
        self.hospitals_entry = ttk.Entry(hospitals_frame, width=8)
        self.hospitals_entry.pack(side=tk.LEFT, padx=(0, 5))
        ttk.Label(hospitals_frame, text="家").pack(side=tk.LEFT)
        
        facilities_frame = ttk.Frame(filter_frame)
        facilities_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(facilities_frame, text="交通设施:", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=(0, 10))
        
        self.has_high_speed_rail = tk.BooleanVar()
        self.has_airport = tk.BooleanVar()
        
        ttk.Checkbutton(facilities_frame, text="有高铁", variable=self.has_high_speed_rail).pack(side=tk.LEFT, padx=(0, 20))
        ttk.Checkbutton(facilities_frame, text="有机场", variable=self.has_airport).pack(side=tk.LEFT)
        
        life_expectancy_frame = ttk.Frame(filter_frame)
        life_expectancy_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(life_expectancy_frame, text="平均寿命:", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Label(life_expectancy_frame, text=">").pack(side=tk.LEFT, padx=(0, 5))
        self.life_expectancy_entry = ttk.Entry(life_expectancy_frame, width=8)
        self.life_expectancy_entry.pack(side=tk.LEFT, padx=(0, 5))
        ttk.Label(life_expectancy_frame, text="岁").pack(side=tk.LEFT)
        
        altitude_frame = ttk.Frame(filter_frame)
        altitude_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(altitude_frame, text="海拔范围 (米):", font=("Arial", 10, "bold")).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Label(altitude_frame, text="最低:").pack(side=tk.LEFT, padx=(0, 5))
        self.min_altitude_entry = ttk.Entry(altitude_frame, width=8)
        self.min_altitude_entry.pack(side=tk.LEFT, padx=(0, 15))
        
        ttk.Label(altitude_frame, text="最高:").pack(side=tk.LEFT, padx=(0, 5))
        self.max_altitude_entry = ttk.Entry(altitude_frame, width=8)
        self.max_altitude_entry.pack(side=tk.LEFT)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(button_frame, text="筛选城市", command=self.filter_cities).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="重置条件", command=self.reset_filters).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="显示全部城市", command=self.show_all_cities).pack(side=tk.LEFT)
        
        result_frame = ttk.LabelFrame(main_frame, text="筛选结果", padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        self.result_count_label = ttk.Label(result_frame, text="共找到 0 个城市", font=("Arial", 10))
        self.result_count_label.pack(anchor=tk.W, pady=(0, 5))
        
        columns = ("城市", "最低气温", "最高气温", "空气质量占比", "平均房价", "三甲医院", "高铁", "机场", "平均寿命", "海拔")
        self.result_tree = ttk.Treeview(result_frame, columns=columns, show="headings", height=12)
        
        column_widths = {
            "城市": 80,
            "最低气温": 70,
            "最高气温": 70,
            "空气质量占比": 90,
            "平均房价": 90,
            "三甲医院": 70,
            "高铁": 50,
            "机场": 50,
            "平均寿命": 70,
            "海拔": 60
        }
        
        for col in columns:
            self.result_tree.heading(col, text=col)
            self.result_tree.column(col, width=column_widths[col], anchor=tk.CENTER)
        
        scrollbar_y = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.result_tree.yview)
        scrollbar_x = ttk.Scrollbar(result_frame, orient=tk.HORIZONTAL, command=self.result_tree.xview)
        self.result_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.result_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.show_all_cities()
        
    def filter_cities(self):
        filtered_cities = CITIES.copy()
        
        if self.min_temp_entry.get():
            try:
                min_temp = float(self.min_temp_entry.get())
                filtered_cities = [city for city in filtered_cities if city["min_temp"] >= min_temp]
            except ValueError:
                messagebox.showerror("错误", "最低气温必须是数字")
                return
        
        if self.max_temp_entry.get():
            try:
                max_temp = float(self.max_temp_entry.get())
                filtered_cities = [city for city in filtered_cities if city["max_temp"] <= max_temp]
            except ValueError:
                messagebox.showerror("错误", "最高气温必须是数字")
                return
        
        if self.air_quality_entry.get():
            try:
                air_quality = float(self.air_quality_entry.get())
                filtered_cities = [city for city in filtered_cities if city["air_quality_ratio"] >= air_quality]
            except ValueError:
                messagebox.showerror("错误", "空气质量占比必须是数字")
                return
        
        if self.house_price_entry.get():
            try:
                house_price = float(self.house_price_entry.get())
                filtered_cities = [city for city in filtered_cities if city["avg_house_price"] <= house_price]
            except ValueError:
                messagebox.showerror("错误", "平均房价必须是数字")
                return
        
        if self.hospitals_entry.get():
            try:
                hospitals = int(self.hospitals_entry.get())
                filtered_cities = [city for city in filtered_cities if city["top_hospitals"] >= hospitals]
            except ValueError:
                messagebox.showerror("错误", "三甲医院数量必须是整数")
                return
        
        if self.has_high_speed_rail.get():
            filtered_cities = [city for city in filtered_cities if city["has_high_speed_rail"]]
        
        if self.has_airport.get():
            filtered_cities = [city for city in filtered_cities if city["has_airport"]]
        
        if self.life_expectancy_entry.get():
            try:
                life_expectancy = float(self.life_expectancy_entry.get())
                filtered_cities = [city for city in filtered_cities if city["avg_life_expectancy"] > life_expectancy]
            except ValueError:
                messagebox.showerror("错误", "平均寿命必须是数字")
                return
        
        if self.min_altitude_entry.get():
            try:
                min_altitude = float(self.min_altitude_entry.get())
                filtered_cities = [city for city in filtered_cities if city["altitude"] >= min_altitude]
            except ValueError:
                messagebox.showerror("错误", "最低海拔必须是数字")
                return
        
        if self.max_altitude_entry.get():
            try:
                max_altitude = float(self.max_altitude_entry.get())
                filtered_cities = [city for city in filtered_cities if city["altitude"] <= max_altitude]
            except ValueError:
                messagebox.showerror("错误", "最高海拔必须是数字")
                return
        
        self.display_results(filtered_cities)
        
    def display_results(self, cities):
        for item in self.result_tree.get_children():
            self.result_tree.delete(item)
        
        result_count = len(cities)
        self.result_count_label.config(text=f"共找到 {result_count} 个城市")
        
        if not cities:
            self.result_tree.insert("", tk.END, values=("没有找到符合条件的城市，请调整筛选条件。", "", "", "", "", "", "", "", "", ""))
            return
        
        for city in cities:
            self.result_tree.insert("", tk.END, values=(
                city["name"],
                city["min_temp"],
                city["max_temp"],
                f"{city['air_quality_ratio']}%",
                city["avg_house_price"],
                city["top_hospitals"],
                "是" if city["has_high_speed_rail"] else "否",
                "是" if city["has_airport"] else "否",
                city["avg_life_expectancy"],
                city["altitude"]
            ))
        
    def reset_filters(self):
        self.min_temp_entry.delete(0, tk.END)
        self.max_temp_entry.delete(0, tk.END)
        self.air_quality_entry.delete(0, tk.END)
        self.house_price_entry.delete(0, tk.END)
        self.hospitals_entry.delete(0, tk.END)
        self.has_high_speed_rail.set(False)
        self.has_airport.set(False)
        self.life_expectancy_entry.delete(0, tk.END)
        self.min_altitude_entry.delete(0, tk.END)
        self.max_altitude_entry.delete(0, tk.END)
        
        self.show_all_cities()
        
    def show_all_cities(self):
        self.display_results(CITIES)

def main():
    root = tk.Tk()
    app = CityFilterApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
