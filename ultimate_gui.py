import tkinter as tk
from tkinter import ttk, messagebox
import ctypes
from PIL import Image, ImageTk
import os

# 定義 18 種屬性名稱
TYPE_NAMES = [
    "一般", "火", "水", "草", "電", "冰", "格鬥", "毒", "地面",
    "飛行", "超能力", "蟲", "岩石", "幽靈", "龍", "鋼", "惡", "妖精"
]

# 建立屬性名稱對應到索引的字典 (方便查找)
# 例如: {"一般": 0, "火": 1, ...}
TYPE_MAP = {name: i for i, name in enumerate(TYPE_NAMES)}

# 屬性顏色字典 (十六進制顏色代碼)
TYPE_COLORS = {
    "一般": "#A8A878",
    "火": "#F08030",
    "水": "#6890F0",
    "草": "#78C850",
    "電": "#F8D030",
    "冰": "#98D8D8",
    "格鬥": "#C03028",
    "毒": "#A040A0",
    "地面": "#E0C068",
    "飛行": "#A890F0",
    "超能力": "#F85888",
    "蟲": "#A8B820",
    "岩石": "#B8A038",
    "幽靈": "#705898",
    "龍": "#7038F8",
    "鋼": "#B8B8D0",
    "惡": "#705848",
    "妖精": "#EE99AC"
}

# 18x18 的相剋表 (Row: 攻擊方, Col: 防禦方)
# 數值代表傷害倍率
TYPE_CHART = [
    # 攻 \ 防  普   火   水   草   電   冰   鬥   毒   地   飛   超   蟲   岩   鬼   龍   鋼   惡   妖
    [1,   1,   1,   1,   1,   1,   1,   1,   1,   1,   1,   1,  0.5, 0,   1,  0.5, 1,   1],
    [1,  0.5, 0.5,  2,   1,   2,   1,   1,   1,   1,   1,   2,  0.5, 1,  0.5,  2,   1,   1],
    [1,   2,  0.5, 0.5,  1,   1,   1,   1,   2,   1,   1,   1,   2,   1,  0.5,  1,   1,   1],
    [1,  0.5,  2,  0.5,  1,   1,   1,  0.5,  2,  0.5,  1,  0.5,  2,   1,  0.5, 0.5,  1,   1],
    [1,   1,   2,  0.5, 0.5,  1,   1,   1,   0,   2,   1,   1,   1,   1,  0.5,  1,   1,   1],
    [1,  0.5, 0.5,  2,   1,  0.5,  1,   1,   2,   2,   1,   1,   1,   1,   2,  0.5,  1,   1],
    [2,   1,   1,   1,   1,   2,   1,  0.5,  1,  0.5, 0.5, 0.5,  2,   0,   1,   2,   2,  0.5],
    [1,   1,   1,   2,   1,   1,   1,  0.5, 0.5,  1,   1,   1,  0.5, 0.5,  1,   0,   1,   2],
    [1,   2,   1,  0.5,  2,   1,   1,   2,   1,   0,   1,  0.5,  2,   1,   1,   2,   1,   1],
    [1,   1,   1,   2,  0.5,  1,   2,   1,   1,   1,   1,   2,  0.5, 1,   1,  0.5,  1,   1],
    [1,   1,   1,   1,   1,   1,   2,   2,   1,   1,  0.5,  1,   1,   1,   1,  0.5,  0,   1],
    [1,  0.5,  1,   2,   1,   1,  0.5, 0.5,  1,  0.5,  2,   1,   1,  0.5,  1,  0.5,  2,  0.5],
    [1,   2,   1,   1,   1,   2,  0.5,  1,  0.5,  2,   1,   2,   1,   1,   1,  0.5,  1,   1],
    [0,   1,   1,   1,   1,   1,   1,   1,   1,   1,   2,   1,   1,   2,   1,   1,  0.5,  1],
    [1,   1,   1,   1,   1,   1,   1,   1,   1,   1,   1,   1,   1,   1,   2,  0.5,  1,   0],
    [1,  0.5, 0.5,  1,   1,   2,   1,   1,   1,   1,   1,   1,   2,   1,   1,  0.5,  1,   2],
    [1,   1,   1,   1,   1,   1,  0.5,  1,   1,   1,   2,   1,   1,   2,   1,   1,  0.5, 0.5],
    [1,  0.5,  1,   1,   1,   1,   2,  0.5,  1,   1,   1,   1,   1,   1,   2,  0.5,  1,   1]
]

def get_type_id(type_name):
    """將輸入的文字轉為 ID，若找不到則回傳 None"""
    return TYPE_MAP.get(type_name)

def analyze_defense(type1_id, type2_id=None):
    """計算並回傳弱點分析結果"""
    
    # 儲存不同倍率的結果
    results = {
        4.0: [],
        2.0: [],
        0.0: [], # 免疫
        0.5: [],
        0.25: []
    }

    # 遍歷 18 種攻擊屬性 (attack_type_id)
    for atk_id in range(18):
        multiplier = TYPE_CHART[atk_id][type1_id]
        
        # 如果有第二屬性，將倍率相乘
        if type2_id is not None:
            multiplier *= TYPE_CHART[atk_id][type2_id]
        
        # 將該屬性加入對應的倍率清單中
        if multiplier in results:
            results[multiplier].append(TYPE_NAMES[atk_id])

    # 組合成字串
    output = "=== 防禦分析 (誰打你比較痛?) ===\n"
    if results[4.0]:
        output += f"【4倍 致命】: {' '.join(results[4.0])}\n"
    if results[2.0]:
        output += f"【2倍 弱點】: {' '.join(results[2.0])}\n"
    if results[0.0]:
        output += f"【完全免疫】: {' '.join(results[0.0])}\n"
    if results[0.5]:
        output += f"【0.5倍 抗】: {' '.join(results[0.5])}\n"
    if results[0.25]:
        output += f"【0.25倍 抗】: {' '.join(results[0.25])}\n"
    output += "==============================="
    
    return output

class PokemonTypeAnalyzer:
    def __init__(self, root):
        self.root = root
        self.root.title("寶可夢屬性相克分析器")
        self.root.geometry("600x500")
        self.root.configure(bg="#FFFFFF")  # 白色背景
        
        # 加載屬性圖標 (如果存在圖片檔案)
        # 注意：圖標載入必須在root創建之後
        # self.load_type_icons()
        
        # 自定義字體設定 (更改此處以使用特定字體，例如 "Times New Roman", "Consolas" 等)
        self.font_family = "JasonHandwriting2" 
        self.title_font = (self.font_family, 16, "bold")
        self.label_font = (self.font_family, 12, "bold")
        self.button_font = (self.font_family, 10, "bold")
        self.text_font = (self.font_family, 10)
        
        # 高級感樣式
        style = ttk.Style()
        style.configure("Elegant.TLabel", background="#FFFFFF", foreground="#000000", font=self.label_font)
        style.configure("Elegant.TButton", background="#F0F0F0", foreground="#000000", font=self.button_font, relief="raised", borderwidth=2)
        style.map("Elegant.TButton", background=[("active", "#E0E0E0")])
        style.configure("Elegant.TCombobox", fieldbackground="#FFFFFF", background="#F0F0F0", foreground="#000000", font=self.button_font)
        
        # 標題
        title_label = ttk.Label(root, text="寶可夢屬性相剋分析器", style="Elegant.TLabel", font=self.title_font)
        title_label.pack(pady=10)
        
        # 支援屬性顯示
        types_label = ttk.Label(root, text=f"支援屬性: {', '.join(TYPE_NAMES)}", style="Elegant.TLabel", font=self.label_font, wraplength=550)
        types_label.pack(pady=5)
        
        # 輸入框架
        input_frame = ttk.Frame(root, style="Elegant.TFrame")
        input_frame.pack(pady=10)
        
        ttk.Label(input_frame, text="第一屬性:", style="Elegant.TLabel", font=self.label_font).grid(row=0, column=0, padx=5, pady=5)
        self.type1_combo = ttk.Combobox(input_frame, values=TYPE_NAMES, state="readonly", style="Elegant.TCombobox", font=self.button_font)
        self.type1_combo.current(0)  # 預設為第一個屬性
        self.type1_combo.grid(row=0, column=1, padx=5, pady=5)
        self.type1_color_label = tk.Label(input_frame, text="", bg="#FFFFFF", relief="solid", borderwidth=2)
        self.type1_color_label.grid(row=0, column=2, padx=5, pady=5)
        
        ttk.Label(input_frame, text="第二屬性 (可選):", style="Elegant.TLabel", font=self.label_font).grid(row=1, column=0, padx=5, pady=5)
        self.type2_combo = ttk.Combobox(input_frame, values=["無"] + TYPE_NAMES, state="readonly", style="Elegant.TCombobox", font=self.button_font)
        self.type2_combo.current(0)  # 預設為"無"
        self.type2_combo.grid(row=1, column=1, padx=5, pady=5)
        self.type2_color_label = tk.Label(input_frame, text="", bg="#D0D0D0", relief="solid", borderwidth=2)  # 預設為灰色表示無
        self.type2_color_label.grid(row=1, column=2, padx=5, pady=5)
        
        # 按鈕區域
        button_frame = ttk.Frame(root, style="Elegant.TFrame")
        button_frame.pack(pady=10)
        
        # 分析按鈕
        analyze_button = ttk.Button(button_frame, text="分析", command=self.analyze, style="Elegant.TButton")
        analyze_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # 清除按鈕
        clear_button = ttk.Button(button_frame, text="清除結果", command=self.clear_result, style="Elegant.TButton")
        clear_button.pack(side=tk.LEFT, padx=(0, 10))
        
        # 主題切換按鈕
        self.theme_var = tk.BooleanVar(value=False)  # False = 亮色, True = 暗色
        theme_button = ttk.Button(button_frame, text="切換暗色主題", command=self.toggle_theme, style="Elegant.TButton")
        theme_button.pack(side=tk.LEFT)
        
        # 結果顯示區域
        result_frame = ttk.Frame(root, style="Elegant.TFrame")
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.result_text = tk.Text(result_frame, wrap=tk.WORD, height=8, bg="#FFFFFF", fg="#000000", font=self.text_font, insertbackground="#000000", relief="sunken", borderwidth=2)
        scrollbar = ttk.Scrollbar(result_frame, command=self.result_text.yview, style="Elegant.Vertical.TScrollbar")
        self.result_text.config(yscrollcommand=scrollbar.set)
        
        self.result_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 為每個屬性添加顏色tag
        for type_name, color in TYPE_COLORS.items():
            self.result_text.tag_configure(type_name, foreground=color)
    
    def load_type_icons(self):
        """加載屬性圖標圖片"""
        icon_dir = os.path.join(os.path.dirname(__file__), "type_icons")
        if not os.path.exists(icon_dir):
            os.makedirs(icon_dir)
            print(f"正在生成屬性圖標到 {icon_dir} 資料夾...")
            self.generate_type_icons(icon_dir)
        
        for type_name in TYPE_NAMES:
            icon_path = os.path.join(icon_dir, f"{type_name}.png")
            if os.path.exists(icon_path):
                try:
                    image = Image.open(icon_path)
                    image = image.resize((30, 30), Image.Resampling.LANCZOS)
                    self.type_icons[type_name] = ImageTk.PhotoImage(image)
                except Exception as e:
                    print(f"載入 {type_name} 圖標失敗: {e}")
            else:
                print(f"圖標檔案不存在: {icon_path}")
    
    def generate_type_icons(self, icon_dir):
        """生成簡單的彩色圓形圖標"""
        from PIL import ImageDraw
        
        for type_name, color in TYPE_COLORS.items():
            # 創建30x30的圖片
            image = Image.new("RGBA", (30, 30), (255, 255, 255, 0))
            draw = ImageDraw.Draw(image)
            
            # 繪製圓形
            draw.ellipse([2, 2, 28, 28], fill=color)
            
            # 保存
            image.save(os.path.join(icon_dir, f"{type_name}.png"))
        
        print("屬性圖標生成完成！")
    
    def update_color_labels(self, event=None):
        # 更新第一屬性
        type1 = self.type1_combo.get()
        if type1 in self.type_icons:
            self.type1_color_label.config(image=self.type_icons[type1], bg="#FFFFFF", text="")
        elif type1 in TYPE_COLORS:
            self.type1_color_label.config(bg=TYPE_COLORS[type1], image="", text="")
        else:
            self.type1_color_label.config(bg="#FFFFFF", image="", text="")
        
        # 更新第二屬性
        type2 = self.type2_combo.get()
        if type2 in self.type_icons:
            self.type2_color_label.config(image=self.type_icons[type2], bg="#FFFFFF", text="")
        elif type2 in TYPE_COLORS:
            self.type2_color_label.config(bg=TYPE_COLORS[type2], image="", text="")
        elif type2 == "無":
            self.type2_color_label.config(bg="#D0D0D0", text="—", fg="#808080", image="")
        else:
            self.type2_color_label.config(bg="#FFFFFF", image="", text="")
    
    def analyze(self):
        type1 = self.type1_combo.get()
        type2 = self.type2_combo.get()
        
        if not type1:
            messagebox.showerror("錯誤", "請選擇第一屬性", bg="#000000", fg="#00FF00")
            return
        
        t1_id = get_type_id(type1)
        t2_id = None
        
        display_name = type1
        if type2 != "無":
            t2_id = get_type_id(type2)
            if t2_id is not None:
                display_name += f" + {type2}"
        
        result = f">> 分析對象: {display_name}\n\n"
        result += analyze_defense(t1_id, t2_id)
        
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, result)
        
        # 為屬性名稱應用顏色
        for type_name in TYPE_NAMES:
            start = "1.0"
            while True:
                start = self.result_text.search(type_name, start, stopindex=tk.END)
                if not start:
                    break
                end = f"{start}+{len(type_name)}c"
                self.result_text.tag_add(type_name, start, end)
                start = end
    
    def toggle_theme(self):
        if self.theme_var.get():
            # 切換到亮色
            self.theme_var.set(False)
            bg_color = "#FFFFFF"
            fg_color = "#000000"
            button_bg = "#F0F0F0"
        else:
            # 切換到暗色
            self.theme_var.set(True)
            bg_color = "#2E2E2E"
            fg_color = "#FFFFFF"
            button_bg = "#4E4E4E"
        
        # 更新根視窗背景
        self.root.configure(bg=bg_color)
        
        # 更新樣式
        style = ttk.Style()
        style.configure("Elegant.TLabel", background=bg_color, foreground=fg_color, font=self.label_font)
        if self.theme_var.get():  # 暗色主題
            style.configure("Elegant.TButton", background=button_bg, foreground="#000000", font=self.button_font, relief="raised", borderwidth=2)
            style.configure("Elegant.TCombobox", fieldbackground=bg_color, background=button_bg, foreground="#000000", font=self.button_font)
        else:  # 亮色主題
            style.configure("Elegant.TButton", background=button_bg, foreground=fg_color, font=self.button_font, relief="raised", borderwidth=2)
            style.configure("Elegant.TCombobox", fieldbackground=bg_color, background=button_bg, foreground=fg_color, font=self.button_font)
        style.map("Elegant.TButton", background=[("active", "#606060" if self.theme_var.get() else "#E0E0E0")])
        style.configure("Elegant.TFrame", background=bg_color)
        style.configure("Elegant.Vertical.TScrollbar", background=button_bg, troughcolor=bg_color, borderwidth=2)
        
        # 更新Text widget
        self.result_text.configure(bg=bg_color, fg=fg_color, insertbackground=fg_color)
        
        # 更新顏色標籤的邊框顏色 (如果需要)
        # color_labels 使用 relief="solid" 提供邊框，不需要額外高亮
        pass
        
        # 更新按鈕文字
        for child in self.root.winfo_children():
            if isinstance(child, ttk.Button) and "切換" in child.cget("text"):
                child.config(text="切換亮色主題" if self.theme_var.get() else "切換暗色主題")
    
    def clear_result(self):
        self.result_text.delete(1.0, tk.END)

if __name__ == "__main__":
    # 設置高 DPI 支援以避免模糊
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
    
    root = tk.Tk()
    app = PokemonTypeAnalyzer(root)
    
    # 在root創建後載入圖標
    app.type_icons = {}
    app.load_type_icons()
    
    # 綁定事件
    app.type1_combo.bind("<<ComboboxSelected>>", app.update_color_labels)
    app.type2_combo.bind("<<ComboboxSelected>>", app.update_color_labels)
    
    # 額外綁定鍵盤導航事件來實現即時預覽
    app.type1_combo.bind("<KeyRelease>", app.update_color_labels)
    app.type2_combo.bind("<KeyRelease>", app.update_color_labels)
    app.type1_combo.bind("<Button-1>", app.update_color_labels)
    app.type2_combo.bind("<Button-1>", app.update_color_labels)
    
    app.update_color_labels()  # 更新初始圖標顯示
    
    root.mainloop()