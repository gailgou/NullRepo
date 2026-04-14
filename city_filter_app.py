import tkinter as tk
from tkinter import ttk, messagebox
from city_data import CITIES

class CityFilterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("中国宜居城市筛选系统")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        self.create_widgets()
        
    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(main_frame, text="中国宜居城市筛选系统", font=("Arial", 18, "bold"))
        title_label.pack(pady=10)
        
        filter_frame = ttk.LabelFrame(main_frame, text="筛选条件", padding="10")
        filter_frame.pack(fill=tk.X, pady=10)
        
        temp_frame = ttk.LabelFrame(filter_frame, text="气温 (°C)", padding="5")
        temp_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(temp_frame, text="最低气温:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.min_temp_entry = ttk.Entry(temp_frame, width=10)
        self.min_temp_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(temp_frame, text="最高气温:").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.max_temp_entry = ttk.Entry(temp_frame, width=10)
        self.max_temp_entry.grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Label(temp_frame, text="平均气温:").grid(row=0, column=4, padx=5, pady=5, sticky=tk.W)
        self.avg_temp_entry = ttk.Entry(temp_frame, width=10)
        self.avg_temp_entry.grid(row=0, column=5, padx=5, pady=5)
        
        air_quality_frame = ttk.LabelFrame(filter_frame, text="空气质量", padding="5")
        air_quality_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(air_quality_frame, text="年均优良天数占比 (%):").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.air_quality_entry = ttk.Entry(air_quality_frame, width=10)
        self.air_quality_entry.grid(row=0, column=1, padx=5, pady=5)
        
        house_price_frame = ttk.LabelFrame(filter_frame, text="平均房价 (元/平方米)", padding="5")
        house_price_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(house_price_frame, text="最高房价:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.house_price_entry = ttk.Entry(house_price_frame, width=15)
        self.house_price_entry.grid(row=0, column=1, padx=5, pady=5)
        
        hospitals_frame = ttk.LabelFrame(filter_frame, text="三甲医院数量", padding="5")
        hospitals_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(hospitals_frame, text="最少数量:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.hospitals_entry = ttk.Entry(hospitals_frame, width=10)
        self.hospitals_entry.grid(row=0, column=1, padx=5, pady=5)
        
        facilities_frame = ttk.LabelFrame(filter_frame, text="交通设施", padding="5")
        facilities_frame.pack(fill=tk.X, pady=5)
        
        self.has_high_speed_rail = tk.BooleanVar()
        self.has_airport = tk.BooleanVar()
        
        ttk.Checkbutton(facilities_frame, text="有高铁", variable=self.has_high_speed_rail).grid(row=0, column=0, padx=10, pady=5, sticky=tk.W)
        ttk.Checkbutton(facilities_frame, text="有机场", variable=self.has_airport).grid(row=0, column=1, padx=10, pady=5, sticky=tk.W)
        
        life_expectancy_frame = ttk.LabelFrame(filter_frame, text="平均寿命 (岁)", padding="5")
        life_expectancy_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(life_expectancy_frame, text="最低平均寿命:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.life_expectancy_entry = ttk.Entry(life_expectancy_frame, width=10)
        self.life_expectancy_entry.grid(row=0, column=1, padx=5, pady=5)
        
        altitude_frame = ttk.LabelFrame(filter_frame, text="海拔高度 (米)", padding="5")
        altitude_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(altitude_frame, text="最低海拔:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.W)
        self.min_altitude_entry = ttk.Entry(altitude_frame, width=10)
        self.min_altitude_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(altitude_frame, text="最高海拔:").grid(row=0, column=2, padx=5, pady=5, sticky=tk.W)
        self.max_altitude_entry = ttk.Entry(altitude_frame, width=10)
        self.max_altitude_entry.grid(row=0, column=3, padx=5, pady=5)
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(button_frame, text="筛选城市", command=self.filter_cities).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="重置条件", command=self.reset_filters).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="显示全部城市", command=self.show_all_cities).pack(side=tk.LEFT, padx=10)
        
        result_frame = ttk.LabelFrame(main_frame, text="筛选结果", padding="10")
        result_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        columns = ("城市", "最低气温", "最高气温", "平均气温", "空气质量占比", "平均房价", "三甲医院", "高铁", "机场", "平均寿命", "海拔")
        self.result_tree = ttk.Treeview(result_frame, columns=columns, show="headings", height=10)
        
        for col in columns:
            self.result_tree.heading(col, text=col)
            self.result_tree.column(col, width=80, anchor=tk.CENTER)
        
        scrollbar = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.result_tree.yview)
        self.result_tree.configure(yscrollcommand=scrollbar.set)
        
        self.result_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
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
        
        if self.avg_temp_entry.get():
            try:
                avg_temp = float(self.avg_temp_entry.get())
                filtered_cities = [city for city in filtered_cities if city["avg_temp"] == avg_temp]
            except ValueError:
                messagebox.showerror("错误", "平均气温必须是数字")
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
        
        if not cities:
            messagebox.showinfo("提示", "没有找到符合条件的城市，请调整筛选条件。")
            return
        
        for city in cities:
            self.result_tree.insert("", tk.END, values=(
                city["name"],
                city["min_temp"],
                city["max_temp"],
                city["avg_temp"],
                f"{city['air_quality_ratio']}%",
                city["avg_house_price"],
                city["top_hospitals"],
                "是" if city["has_high_speed_rail"] else "否",
                "是" if city["has_airport"] else "否",
                city["avg_life_expectancy"],
                city["altitude"]
            ))
        
        result_count = len(cities)
        messagebox.showinfo("筛选完成", f"共找到 {result_count} 个符合条件的城市。")
        
    def reset_filters(self):
        self.min_temp_entry.delete(0, tk.END)
        self.max_temp_entry.delete(0, tk.END)
        self.avg_temp_entry.delete(0, tk.END)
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
