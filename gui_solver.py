import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sys
import threading
sys.path.append('.')
from solver import solve_backpack

# 稀有度颜色
RARITY_COLORS = {
    "绿": "#90EE90",
    "蓝": "#ADD8E6",
    "紫": "#D8BFD8",
    "金": "#FFD700",
    "红": "#FFA07A",
}

# 格子数 -> 稀有度 -> buff_percent (基础数值增幅)
RARITY_BUFF_MAP = {
    1: {
        "绿": {"buff_percent": 0.1, "self_percent": 0.0, "damage_buff_percent": 0.0, "damage_self_percent": 0.0},
        "蓝": {"buff_percent": 0.2, "self_percent": 0.0, "damage_buff_percent": 0.0, "damage_self_percent": 0.0},
        "紫": {"buff_percent": 0.3, "self_percent": 0.0, "damage_buff_percent": 0.0, "damage_self_percent": 0.0},
        "金": {"buff_percent": 0.4, "self_percent": 0.0, "damage_buff_percent": 0.0, "damage_self_percent": 0.0},
    },
    4: {
        "绿": {"buff_percent": 0.0, "self_percent": 0.2, "damage_buff_percent": 0.0, "damage_self_percent": 0.0},
        "蓝": {"buff_percent": 0.0, "self_percent": 0.2, "damage_buff_percent": 0.0, "damage_self_percent": 0.0},
        "紫": {"buff_percent": 0.0, "self_percent": 0.2, "damage_buff_percent": 0.0, "damage_self_percent": 0.0},
        "金": {"buff_percent": 0.0, "self_percent": 0.4, "damage_buff_percent": 0.0, "damage_self_percent": 0.0},
        "红": {"buff_percent": 0.0, "self_percent": 0.0, "damage_buff_percent": 0.0, "damage_self_percent": 0.0},
    },
    5: {
        "红": {"buff_percent": 0.0, "self_percent": 0.4, "damage_buff_percent": 0.0, "damage_self_percent": 0.0},
    },
}

# 模板物品
TEMPLATE_ITEMS = [
    {
        "name": "单格",
        "attr": "火",
        "rarity": "金",
        "cells": [(0,0)],
        "buff_percent": 0.4,
        "self_percent": 0.0,
        "damage_buff_percent": 0.0,
        "damage_self_percent": 0.0,
        "is_attacker": True,
    },
    {
        "name": "双格-竖条",
        "attr": "火",
        "rarity": "金",
        "cells": [(0,0), (0,1)],
        "buff_percent": 0.0,
        "self_percent": 0.0,
        "damage_buff_percent": 0.0,
        "damage_self_percent": 0.0,
        "is_attacker": True,
    },
    {
        "name": "双格-横条",
        "attr": "火",
        "rarity": "金",
        "cells": [(0,0), (1,0)],
        "buff_percent": 0.0,
        "self_percent": 0.0,
        "damage_buff_percent": 0.0,
        "damage_self_percent": 0.0,
        "is_attacker": True,
    },
    {
        "name": "三格-J形",
        "attr": "火",
        "rarity": "金",
        "cells": [(0,1), (1,0), (1,1)],
        "buff_percent": 0.0,
        "self_percent": 0.0,
        "damage_buff_percent": 0.0,
        "damage_self_percent": 0.0,
        "is_attacker": True,
    },
    {
        "name": "三格-L型",
        "attr": "火",
        "rarity": "金",
        "cells": [(0,0), (0,1), (1,0)],
        "buff_percent": 0.0,
        "self_percent": 0.0,
        "damage_buff_percent": 0.0,
        "damage_self_percent": 0.0,
        "is_attacker": True,
    },
    {
        "name": "三格-横条",
        "attr": "火",
        "rarity": "金",
        "cells": [(0,0), (1,0), (2,0)],
        "buff_percent": 0.0,
        "self_percent": 0.0,
        "damage_buff_percent": 0.0,
        "damage_self_percent": 0.0,
        "is_attacker": True,
    },
    {
        "name": "三格-竖条",
        "attr": "火",
        "rarity": "金",
        "cells": [(0,0), (0,1), (0,2)],
        "buff_percent": 0.0,
        "self_percent": 0.0,
        "damage_buff_percent": 0.0,
        "damage_self_percent": 0.0,
        "is_attacker": True,
    },
    {
        "name": "四格-方形",
        "attr": "火",
        "rarity": "金",
        "cells": [(0,0), (0,1), (1,0), (1,1)],
        "buff_percent": 0.0,
        "self_percent": 0.4,
        "damage_buff_percent": 0.0,
        "damage_self_percent": 0.0,
        "is_attacker": True,
    },
    {
        "name": "四格-L型",
        "attr": "火",
        "rarity": "金",
        "cells": [(0,0), (0,1), (0,2), (1,0)],
        "buff_percent": 0.0,
        "self_percent": 0.4,
        "damage_buff_percent": 0.0,
        "damage_self_percent": 0.0,
        "is_attacker": True,
    },
    {
        "name": "四格-J型",
        "attr": "火",
        "rarity": "金",
        "cells": [(0,2), (1,0), (1,1), (1,2)],
        "buff_percent": 0.0,
        "self_percent": 0.4,
        "damage_buff_percent": 0.0,
        "damage_self_percent": 0.0,
        "is_attacker": True,
    },
    {
        "name": "四格-I型",
        "attr": "火",
        "rarity": "金",
        "cells": [(0,0), (0,1), (0,2), (0,3)],
        "buff_percent": 0.0,
        "self_percent": 0.4,
        "damage_buff_percent": 0.0,
        "damage_self_percent": 0.0,
        "is_attacker": True,
    },
    {
        "name": "五格-P型",
        "attr": "火",
        "rarity": "红",
        "cells": [(0,0), (0,1), (0,2), (1,0), (1,1)],
        "buff_percent": 0.0,
        "self_percent": 0.4,
        "damage_buff_percent": 0.0,
        "damage_self_percent": 0.0,
        "is_attacker": True,
    },
    {
        "name": "五格-厚L型",
        "attr": "火",
        "rarity": "红",
        "cells": [(0,1), (0,2), (1,0), (1,1), (1,2)],
        "buff_percent": 0.0,
        "self_percent": 0.4,
        "damage_buff_percent": 0.0,
        "damage_self_percent": 0.0,
        "is_attacker": True,
    },
    {
        "name": "五格-J型",
        "attr": "火",
        "rarity": "红",
        "cells": [(0,3), (1,0), (1,1), (1,2), (1,3)],
        "buff_percent": 0.0,
        "self_percent": 0.4,
        "damage_buff_percent": 0.0,
        "damage_self_percent": 0.0,
        "is_attacker": True,
    },
    {
        "name": "五格-长L型",
        "attr": "火",
        "rarity": "红",
        "cells": [(0,0), (0,1), (0,2), (0,3), (1,0)],
        "buff_percent": 0.0,
        "self_percent": 0.4,
        "damage_buff_percent": 0.0,
        "damage_self_percent": 0.0,
        "is_attacker": True,
    },
    {
        "name": "五格-反Z型",
        "attr": "火",
        "rarity": "红",
        "cells": [(0,2), (1,0), (1,1), (1,2), (2,0)],
        "buff_percent": 0.0,
        "self_percent": 0.4,
        "damage_buff_percent": 0.0,
        "damage_self_percent": 0.0,
        "is_attacker": True,
    },
]

class BackpackSolverApp:
    def __init__(self, root):
        self.root = root
        self.root.title("背包优化求解器")
        self.root.geometry("1400x720")

        # 背包数据
        self.backpack_width = 7
        self.backpack_height = 6
        self.available_cells = set()
        self.backpack_buttons = []

        # 实例列表
        self.items = []
        self.instance_counter = 1

        self.create_widgets()

    def create_widgets(self):
        # 外层水平 PanedWindow：左右分区，右侧比例更大
        outer_pane = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        outer_pane.pack(fill=tk.BOTH, expand=True)

        # 左侧垂直 PanedWindow：上下分区（背包、结果集）
        left_pane = ttk.PanedWindow(outer_pane, orient=tk.VERTICAL)
        outer_pane.add(left_pane, weight=1)  # 左侧权重较小

        # 右上、右下
        right_pane = ttk.PanedWindow(outer_pane, orient=tk.VERTICAL)
        outer_pane.add(right_pane, weight=10)  # 右侧权重较大，更宽

        # ========== 左上：背包编辑 ==========
        backpack_frame = ttk.LabelFrame(left_pane, text="背包可用格子")
        left_pane.add(backpack_frame, weight=1)

        control_frame = ttk.Frame(backpack_frame)
        control_frame.pack(pady=5)

        self.grid_count_label = ttk.Label(backpack_frame, text="总格数：0 / 0", font=('Arial', 10))
        self.grid_count_label.pack(pady=2)

        ttk.Label(control_frame, text="宽:").pack(side=tk.LEFT)
        self.width_var = tk.IntVar(value=self.backpack_width)
        ttk.Spinbox(control_frame, from_=1, to=20, textvariable=self.width_var, width=4,
                    command=self.on_size_change).pack(side=tk.LEFT, padx=2)

        ttk.Label(control_frame, text="高:").pack(side=tk.LEFT)
        self.height_var = tk.IntVar(value=self.backpack_height)
        ttk.Spinbox(control_frame, from_=1, to=20, textvariable=self.height_var, width=4,
                    command=self.on_size_change).pack(side=tk.LEFT, padx=2)

        ttk.Button(control_frame, text="全开", command=self.all_on).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="全关", command=self.all_off).pack(side=tk.LEFT, padx=2)
        ttk.Button(control_frame, text="反选", command=self.invert).pack(side=tk.LEFT, padx=2)

        self.grid_frame = ttk.Frame(backpack_frame)
        self.grid_frame.pack(pady=10)
        self.refresh_backpack_grid()

        # ========== 左下：结果集 ==========
        result_frame = ttk.LabelFrame(left_pane, text="求解结果")
        left_pane.add(result_frame, weight=2)

        mode_frame = ttk.Frame(result_frame)
        mode_frame.pack(pady=5)
        ttk.Label(mode_frame, text="求解模式:").pack(side=tk.LEFT)
        self.mode_var = tk.StringVar(value="weighted")
        mode_combo = ttk.Combobox(mode_frame, textvariable=self.mode_var,
                                values=["two_stage", "weighted"],
                                state="readonly", width=12)
        mode_combo.pack(side=tk.LEFT, padx=5)
        # 设置显示文本
        mode_combo.set("weighted")  # 如果希望显示中文，可以重命名values

        self.solve_btn = ttk.Button(result_frame, text="求解最优摆放", command=self.solve)
        self.solve_btn.pack(pady=5)

        self.result_canvas = tk.Canvas(result_frame, height=300, bg='white')
        self.result_canvas.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.result_info = tk.Text(result_frame, height=5, state=tk.DISABLED)
        self.result_info.pack(fill=tk.X, padx=5, pady=5)

        # ========== 右上：模板库 ==========
        template_frame = ttk.LabelFrame(right_pane, text="模板库（点击添加）")
        right_pane.add(template_frame, weight=1)

        self.template_canvas = tk.Canvas(template_frame, height=150, bg='white')
        self.template_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        template_scroll = ttk.Scrollbar(template_frame, orient=tk.VERTICAL, command=self.template_canvas.yview)
        template_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.template_canvas.config(yscrollcommand=template_scroll.set)
        self.template_inner = ttk.Frame(self.template_canvas)
        self.template_canvas.create_window((0,0), window=self.template_inner, anchor='nw')
        self.template_inner.bind("<Configure>", lambda e: self.template_canvas.config(scrollregion=self.template_canvas.bbox("all")))
        self.bind_mousewheel(self.template_canvas)
        self.populate_templates()

        # ========== 右下：实例列表 ==========
        instance_frame = ttk.LabelFrame(right_pane, text="已添加物品实例（每个实例数量=1）")
        right_pane.add(instance_frame, weight=1)

        self.instance_canvas = tk.Canvas(instance_frame, height=250, bg='white')
        self.instance_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        instance_scroll = ttk.Scrollbar(instance_frame, orient=tk.VERTICAL, command=self.instance_canvas.yview)
        instance_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.instance_canvas.config(yscrollcommand=instance_scroll.set)
        self.instance_inner = ttk.Frame(self.instance_canvas)
        self.instance_canvas.create_window((0,0), window=self.instance_inner, anchor='nw')
        self.instance_inner.bind("<Configure>", lambda e: self.instance_canvas.config(scrollregion=self.instance_canvas.bbox("all")))
        self.bind_mousewheel(self.instance_canvas)
        self.refresh_instance_list()

        # 自定义添加按钮
        custom_btn_frame = ttk.Frame(instance_frame)
        custom_btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(custom_btn_frame, text="自定义添加物品", command=self.add_custom_item).pack(side=tk.LEFT)
        ttk.Button(custom_btn_frame, text="一键清空", command=self.clear_instances).pack(side=tk.LEFT, padx=5)

    def clear_instances(self):
        """清空所有已添加的物品实例"""
        self.items.clear()
        self.instance_counter = 1  # 可选：重置计数器，使后续添加的编号从1开始
        self.refresh_instance_list()
        
    # ---------- 已添加物品总占格计算 ----------
    def update_grid_count(self):
        total_cells_used = sum(len(set(item["cells"])) for item in self.items)
        available_count = len(self.available_cells)
        self.grid_count_label.config(text=f"总格数：{total_cells_used} / {available_count}")

    # ---------- 鼠标滚轮支持 ----------
    def bind_mousewheel(self, canvas):
        def _on_mousewheel(event):
            if event.delta:
                canvas.yview_scroll(-1 * (event.delta // 120), "units")
            else:
                if event.num == 4:
                    canvas.yview_scroll(-1, "units")
                elif event.num == 5:
                    canvas.yview_scroll(1, "units")
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", _on_mousewheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<Button-4>", _on_mousewheel), add="+")
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<Button-4>"), add="+")
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<Button-5>", _on_mousewheel), add="+")
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<Button-5>"), add="+")

    # ================== 背包网格操作（与原版相同） ==================
    def on_size_change(self):
        new_w = self.width_var.get()
        new_h = self.height_var.get()
        if new_w != self.backpack_width or new_h != self.backpack_height:
            old_cells = self.available_cells.copy()
            self.backpack_width = new_w
            self.backpack_height = new_h
            self.available_cells = {(x, y) for (x, y) in old_cells
                                    if x < self.backpack_width and y < self.backpack_height}
            self.refresh_backpack_grid()

    def refresh_backpack_grid(self):
        for widget in self.grid_frame.winfo_children():
            widget.destroy()
        self.backpack_buttons = []
        for y in range(self.backpack_height):
            row_buttons = []
            for x in range(self.backpack_width):
                is_available = (x, y) in self.available_cells
                btn = tk.Button(self.grid_frame, width=2, height=1,
                                bg='lightgreen' if is_available else 'lightgray',
                                command=lambda cx=x, cy=y: self.toggle_cell(cx, cy))
                btn.grid(row=y, column=x, padx=1, pady=1)
                row_buttons.append(btn)
            self.backpack_buttons.append(row_buttons)
        self.update_grid_count()

    def toggle_cell(self, x, y):
        if (x, y) in self.available_cells:
            self.available_cells.remove((x, y))
            self.backpack_buttons[y][x].config(bg='lightgray')
        else:
            self.available_cells.add((x, y))
            self.backpack_buttons[y][x].config(bg='lightgreen')
        self.update_grid_count()

    def all_on(self):
        self.available_cells = {(x, y) for y in range(self.backpack_height)
                                for x in range(self.backpack_width)}
        self.refresh_backpack_grid()

    def all_off(self):
        self.available_cells.clear()
        self.refresh_backpack_grid()

    def invert(self):
        all_cells = {(x, y) for y in range(self.backpack_height) for x in range(self.backpack_width)}
        self.available_cells = all_cells - self.available_cells
        self.refresh_backpack_grid()

    # ================== 模板库 ==================
    def populate_templates(self):
        for widget in self.template_inner.winfo_children():
            widget.destroy()
        headers = ["名称", "属性", "稀有度", "格子数", "形状", "基础增幅", "伤害增幅", "攻击型", "操作"]
        for col, text in enumerate(headers):
            lbl = ttk.Label(self.template_inner, text=text, font=('Arial', 9, 'bold'))
            lbl.grid(row=0, column=col, padx=2, pady=2, sticky='w')
        for idx, tmpl in enumerate(TEMPLATE_ITEMS):
            num_cells = len(set(tmpl["cells"]))
            ttk.Label(self.template_inner, text=tmpl["name"]).grid(row=idx+1, column=0, padx=2, pady=2)
            ttk.Label(self.template_inner, text=tmpl["attr"]).grid(row=idx+1, column=1, padx=2, pady=2)
            ttk.Label(self.template_inner, text=tmpl["rarity"]).grid(row=idx+1, column=2, padx=2, pady=2)
            ttk.Label(self.template_inner, text=str(num_cells)).grid(row=idx+1, column=3, padx=2, pady=2)

            shape_canvas = tk.Canvas(self.template_inner, width=50, height=50, bg='white')
            shape_canvas.grid(row=idx+1, column=4, padx=2, pady=2)
            self.draw_small_shape(shape_canvas, tmpl["cells"])

            base_txt = f"{tmpl['buff_percent']*100:.2f}% / {tmpl['self_percent']*100:.2f}%"
            ttk.Label(self.template_inner, text=base_txt).grid(row=idx+1, column=5, padx=2, pady=2)

            dmg_txt = f"{tmpl['damage_buff_percent']*100:.2f}% / {tmpl['damage_self_percent']*100:.2f}%"
            ttk.Label(self.template_inner, text=dmg_txt).grid(row=idx+1, column=6, padx=2, pady=2)

            attacker_txt = "是" if tmpl["is_attacker"] else "否"
            ttk.Label(self.template_inner, text=attacker_txt).grid(row=idx+1, column=7, padx=2, pady=2)

            add_btn = ttk.Button(self.template_inner, text="添加",
                                command=lambda t=tmpl: self.add_instance_from_template(t))
            add_btn.grid(row=idx+1, column=8, padx=2, pady=2)

    def draw_small_shape(self, canvas, cells):
        canvas.delete("all")
        if not cells:
            return
        min_dx = min(dx for dx, dy in cells)
        min_dy = min(dy for dx, dy in cells)
        normalized = [(dx - min_dx, dy - min_dy) for dx, dy in cells]
        cell_size = 10
        for (dx, dy) in normalized:
            x1 = dx * cell_size + 5
            y1 = dy * cell_size + 5
            x2 = x1 + cell_size - 2
            y2 = y1 + cell_size - 2
            canvas.create_rectangle(x1, y1, x2, y2, fill='orange', outline='black')

    # ================== 实例列表 ==================
    def add_instance_from_template(self, template):
        import copy
        new_item = copy.deepcopy(template)
        new_item["max_copies"] = 1
        new_item["name"] = f"{template['name']}_{self.instance_counter}"
        self.items.append(new_item)
        self.instance_counter += 1
        self.refresh_instance_list()

    def add_custom_item(self):
        new_item = self.edit_item_dialog(None)
        if new_item is not None:
            new_item["max_copies"] = 1
            new_item["name"] = f"自定义_{self.instance_counter}"
            self.items.append(new_item)
            self.instance_counter += 1
            self.refresh_instance_list()

    def edit_instance(self, idx):
        old_item = self.items[idx]
        new_item = self.edit_item_dialog(old_item)
        if new_item is not None:
            new_item["max_copies"] = 1
            self.items[idx] = new_item
            self.refresh_instance_list()

    def delete_instance(self, idx):
        """直接删除实例，无需确认"""
        if 0 <= idx < len(self.items):
            del self.items[idx]
            self.refresh_instance_list()

    def _update_item_field(self, idx, field, value):
        """当实例列表中的可编辑字段变化时，更新 self.items[idx]"""
        try:
            if field in ("buff_percent", "self_percent", "damage_buff_percent", "damage_self_percent"):
                self.items[idx][field] = float(value)
            elif field == "is_attacker":
                self.items[idx][field] = bool(value)
            else:  # attr, rarity
                self.items[idx][field] = value
        except (ValueError, IndexError, KeyError):
            pass  # 忽略非法输入

    def _on_rarity_change_in_list(self, idx):
        """实例列表中稀有度变化时，根据 RARITY_BUFF_MAP 更新 buff 等字段"""
        item = self.items[idx]
        rarity = item["_vars"]["rarity"].get()
        num_cells = len(set(item["cells"]))
        defaults = RARITY_BUFF_MAP.get(num_cells, {}).get(rarity, {})

        # 更新 self.items[idx] 中的字段
        item["rarity"] = rarity
        item["buff_percent"] = defaults.get("buff_percent", 0.0)
        item["self_percent"] = defaults.get("self_percent", 0.0)
        item["damage_buff_percent"] = defaults.get("damage_buff_percent", 0.0)
        item["damage_self_percent"] = defaults.get("damage_self_percent", 0.0)

        # 更新 UI 变量
        vars = item["_vars"]
        vars["buff_percent"].set(item["buff_percent"])
        vars["self_percent"].set(item["self_percent"])
        vars["damage_buff_percent"].set(item["damage_buff_percent"])
        vars["damage_self_percent"].set(item["damage_self_percent"])
        
    def refresh_instance_list(self):
        for widget in self.instance_inner.winfo_children():
            widget.destroy()

        headers = [
            ("编号", 4), ("名称", 10), ("属性", 4), ("稀有度", 4), ("格子数", 4),
            ("形状", 6), ("buff%", 5), ("self%", 5), ("dbuff%", 5), ("dself%", 5),
            ("攻击型", 2), ("操作", 6)
        ]
        for col, (text, width) in enumerate(headers):
            lbl = ttk.Label(self.instance_inner, text=text, font=('Arial', 9, 'bold'), width=width)
            lbl.grid(row=0, column=col, padx=2, pady=2, sticky='w')

        for idx, item in enumerate(self.items):
            # 编号
            ttk.Label(self.instance_inner, text=str(idx+1), width=4).grid(
                row=idx+1, column=0, padx=2, pady=2)
            # 名称（不可编辑）
            ttk.Label(self.instance_inner, text=item["name"], width=10).grid(
                row=idx+1, column=1, padx=2, pady=2)

            # 属性 Combobox
            attr_var = tk.StringVar(value=item["attr"])
            attr_cb = ttk.Combobox(self.instance_inner, textvariable=attr_var,
                                values=["金", "木", "水", "火", "土"],
                                state="readonly", width=4)
            attr_cb.grid(row=idx+1, column=2, padx=2, pady=2)
            attr_var.trace_add("write", lambda *args, i=idx, v=attr_var: self._update_item_field(i, "attr", v.get()))

            # 稀有度 Combobox
            rarity_var = tk.StringVar(value=item["rarity"])
            rarity_cb = ttk.Combobox(self.instance_inner, textvariable=rarity_var,
                                    values=["绿", "蓝", "紫", "金", "红"],
                                    state="readonly", width=4)
            rarity_cb.grid(row=idx+1, column=3, padx=2, pady=2)
            # 绑定稀有度变化事件，自动更新 buff
            rarity_cb.bind("<<ComboboxSelected>>", lambda e, i=idx: self._on_rarity_change_in_list(i))

            # 格子数
            num_cells = len(set(item["cells"]))
            ttk.Label(self.instance_inner, text=str(num_cells), width=4).grid(
                row=idx+1, column=4, padx=2, pady=2)

            # 形状预览
            shape_canvas = tk.Canvas(self.instance_inner, width=50, height=50, bg='white')
            shape_canvas.grid(row=idx+1, column=5, padx=2, pady=2)
            self.draw_small_shape(shape_canvas, item["cells"])

            # buff% Entry
            buff_var = tk.DoubleVar(value=item.get("buff_percent", 0.0))
            buff_entry = ttk.Entry(self.instance_inner, textvariable=buff_var, width=5)
            buff_entry.grid(row=idx+1, column=6, padx=2, pady=2)
            buff_var.trace_add("write", lambda *args, i=idx, v=buff_var: self._update_item_field(i, "buff_percent", v.get()))

            # self% Entry
            self_var = tk.DoubleVar(value=item.get("self_percent", 0.0))
            self_entry = ttk.Entry(self.instance_inner, textvariable=self_var, width=5)
            self_entry.grid(row=idx+1, column=7, padx=2, pady=2)
            self_var.trace_add("write", lambda *args, i=idx, v=self_var: self._update_item_field(i, "self_percent", v.get()))

            # dbuff% Entry
            dbuff_var = tk.DoubleVar(value=item.get("damage_buff_percent", 0.0))
            dbuff_entry = ttk.Entry(self.instance_inner, textvariable=dbuff_var, width=5)
            dbuff_entry.grid(row=idx+1, column=8, padx=2, pady=2)
            dbuff_var.trace_add("write", lambda *args, i=idx, v=dbuff_var: self._update_item_field(i, "damage_buff_percent", v.get()))

            # dself% Entry
            dself_var = tk.DoubleVar(value=item.get("damage_self_percent", 0.0))
            dself_entry = ttk.Entry(self.instance_inner, textvariable=dself_var, width=5)
            dself_entry.grid(row=idx+1, column=9, padx=2, pady=2)
            dself_var.trace_add("write", lambda *args, i=idx, v=dself_var: self._update_item_field(i, "damage_self_percent", v.get()))

            # 攻击型 Checkbutton
            attacker_var = tk.BooleanVar(value=item.get("is_attacker", True))
            attacker_cb = ttk.Checkbutton(self.instance_inner, variable=attacker_var)
            attacker_cb.grid(row=idx+1, column=10, padx=2, pady=2)
            attacker_var.trace_add("write", lambda *args, i=idx, v=attacker_var: self._update_item_field(i, "is_attacker", v.get()))

            # 删除按钮（无确认）
            del_btn = ttk.Button(self.instance_inner, text="删除", width=6,
                                command=lambda i=idx: self.delete_instance(i))
            del_btn.grid(row=idx+1, column=11, padx=2, pady=2)

            # 存储变量引用，便于后续更新
            item["_vars"] = {
                "attr": attr_var,
                "rarity": rarity_var,
                "buff_percent": buff_var,
                "self_percent": self_var,
                "damage_buff_percent": dbuff_var,
                "damage_self_percent": dself_var,
                "is_attacker": attacker_var
            }

        self.update_grid_count()

    # ================== 物品编辑对话框（无 max_copies 输入） ==================
    def edit_item_dialog(self, item=None):
        dialog = tk.Toplevel(self.root)
        dialog.title("物品编辑" if item is None else "编辑物品")
        dialog.transient(self.root)
        dialog.grab_set()
        row = 0

        # 名称
        ttk.Label(dialog, text="名称(可空):").grid(row=row, column=0, sticky='e', padx=5, pady=2)
        name_var = tk.StringVar(value=item["name"] if item else "")
        ttk.Entry(dialog, textvariable=name_var).grid(row=row, column=1, padx=5, pady=2)
        row += 1

        # 属性
        ttk.Label(dialog, text="属性:").grid(row=row, column=0, sticky='e', padx=5, pady=2)
        attr_var = tk.StringVar(value=item["attr"] if item else "火")
        attrs = ["金", "木", "水", "火", "土"]
        ttk.Combobox(dialog, textvariable=attr_var, values=attrs, state="readonly").grid(
            row=row, column=1, padx=5, pady=2)
        row += 1

        # 稀有度下拉框，保存为变量 rarity_combo
        ttk.Label(dialog, text="稀有度:").grid(row=row, column=0, sticky='e', padx=5, pady=2)
        rarity_var = tk.StringVar(value=item["rarity"] if item else "绿")
        rarities = ["绿", "蓝", "紫", "金", "红"]
        rarity_combo = ttk.Combobox(dialog, textvariable=rarity_var, values=rarities, state="readonly")
        rarity_combo.grid(row=row, column=1, padx=5, pady=2)
        row += 1

        # 先初始化形状（至少一个格子），供后续 get_default_buffs 使用
        if item:
            min_dx = min(dx for dx, dy in item["cells"])
            min_dy = min(dy for dx, dy in item["cells"])
            shape_cells = {(dx - min_dx, dy - min_dy) for dx, dy in item["cells"]}
        else:
            shape_cells = {(0,0)}

        # 获取默认 buff 的函数
        def get_default_buffs(num_cells, rarity):
            rules = RARITY_BUFF_MAP.get(num_cells, {})
            return rules.get(rarity, {})

        # 初始化默认 buff 值
        defaults = get_default_buffs(len(shape_cells), rarity_var.get())

        # 基础数值增幅
        ttk.Label(dialog, text="buff_percent:").grid(row=row, column=0, sticky='e', padx=5, pady=2)
        buff_var = tk.DoubleVar(value=defaults.get("buff_percent", 0.0))
        ttk.Entry(dialog, textvariable=buff_var, width=10).grid(row=row, column=1, padx=5, pady=2)
        row += 1

        ttk.Label(dialog, text="self_percent:").grid(row=row, column=0, sticky='e', padx=5, pady=2)
        self_var = tk.DoubleVar(value=defaults.get("self_percent", 0.0))
        ttk.Entry(dialog, textvariable=self_var, width=10).grid(row=row, column=1, padx=5, pady=2)
        row += 1

        # 伤害增幅
        ttk.Label(dialog, text="damage_buff_percent:").grid(row=row, column=0, sticky='e', padx=5, pady=2)
        dbuff_var = tk.DoubleVar(value=defaults.get("damage_buff_percent", 0.0))
        ttk.Entry(dialog, textvariable=dbuff_var, width=10).grid(row=row, column=1, padx=5, pady=2)
        row += 1

        ttk.Label(dialog, text="damage_self_percent:").grid(row=row, column=0, sticky='e', padx=5, pady=2)
        dself_var = tk.DoubleVar(value=defaults.get("damage_self_percent", 0.0))
        ttk.Entry(dialog, textvariable=dself_var, width=10).grid(row=row, column=1, padx=5, pady=2)
        row += 1

        # 攻击型
        is_attacker_var = tk.BooleanVar(value=item["is_attacker"] if item else True)
        ttk.Checkbutton(dialog, text="攻击型", variable=is_attacker_var).grid(
            row=row, column=1, sticky='w', padx=5, pady=2)
        row += 1

        # 形状编辑
        ttk.Label(dialog, text="形状（点击格子）:").grid(row=row, column=0, sticky='ne', padx=5, pady=2)
        shape_frame = ttk.Frame(dialog)
        shape_frame.grid(row=row, column=1, padx=5, pady=2)
        row += 1

        shape_buttons = []

        def toggle_shape_cell(cx, cy):
            if (cx, cy) in shape_cells:
                shape_cells.remove((cx, cy))
                shape_buttons[cy][cx].config(bg='lightgray')
            else:
                shape_cells.add((cx, cy))
                shape_buttons[cy][cx].config(bg='orange')
            # 形状变化后更新 buff 字段
            update_buffs_from_shape_and_rarity()

        for sy in range(5):
            row_buttons = []
            for sx in range(5):
                is_selected = (sx, sy) in shape_cells
                btn = tk.Button(shape_frame, width=2, height=1,
                                bg='orange' if is_selected else 'lightgray',
                                command=lambda cx=sx, cy=sy: toggle_shape_cell(cx, cy))
                btn.grid(row=sy, column=sx, padx=1, pady=1)
                row_buttons.append(btn)
            shape_buttons.append(row_buttons)

        def update_buffs_from_shape_and_rarity():
            num_cells = len(shape_cells)
            defaults = get_default_buffs(num_cells, rarity_var.get())
            buff_var.set(defaults.get("buff_percent", 0.0))
            self_var.set(defaults.get("self_percent", 0.0))
            dbuff_var.set(defaults.get("damage_buff_percent", 0.0))
            dself_var.set(defaults.get("damage_self_percent", 0.0))

        # 绑定稀有度变化事件
        rarity_combo.bind("<<ComboboxSelected>>", lambda e: update_buffs_from_shape_and_rarity())

        # 确定/取消按钮
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=row+1, column=0, columnspan=2, pady=10)
        result = {'item': None}

        def on_ok():
            name = name_var.get().strip()
            if not name:
                name = f"自定义_{self.instance_counter}"
            if not shape_cells:
                messagebox.showerror("错误", "形状不能为空")
                return
            cells = list(shape_cells)
            min_dx = min(dx for dx, dy in cells)
            min_dy = min(dy for dx, dy in cells)
            normalized = [(dx - min_dx, dy - min_dy) for dx, dy in cells]
            new_item = {
                "name": name,
                "attr": attr_var.get(),
                "rarity": rarity_var.get(),
                "cells": normalized,
                "buff_percent": buff_var.get(),
                "self_percent": self_var.get(),
                "damage_buff_percent": dbuff_var.get(),
                "damage_self_percent": dself_var.get(),
                "is_attacker": is_attacker_var.get(),
                "max_copies": 1,
            }
            result['item'] = new_item
            dialog.destroy()

        def on_cancel():
            dialog.destroy()

        ttk.Button(button_frame, text="确定", command=on_ok).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="取消", command=on_cancel).pack(side=tk.LEFT, padx=5)

        self.root.wait_window(dialog)
        return result['item']

    # ================== 求解与可视化 ==================
    def solve(self):
        if not self.available_cells:
            messagebox.showwarning("提示", "背包没有可用格子")
            return
        if not self.items:
            messagebox.showwarning("提示", "请先添加物品实例")
            return

        total_cells_used = sum(len(set(item["cells"])) for item in self.items)
        available_count = len(self.available_cells)

        if total_cells_used > available_count:
            messagebox.showerror("错误", f"物品总格数（{total_cells_used}）超过背包空间（{available_count}），无法全部放入。")
            return

        # 禁用按钮并显示计算中
        self.solve_btn.config(state=tk.DISABLED)
        self.result_info.config(state=tk.NORMAL)
        self.result_info.delete(1.0, tk.END)
        self.result_info.insert(tk.END, "正在计算中...")
        self.result_info.config(state=tk.DISABLED)
        self.root.update_idletasks()

        def worker():
            try:
                mode = self.mode_var.get()
                status, base_total, damage_total, grid_indices = solve_backpack(
                    available_cells=list(self.available_cells),
                    items=self.items,
                    require_full=False,
                    time_limit=30,
                    mode=mode
                )
                self.root.after(0, self._on_solve_finished, status, base_total, damage_total, grid_indices)
            except Exception as e:
                self.root.after(0, self._on_solve_error, str(e))

        threading.Thread(target=worker, daemon=True).start()

    def _on_solve_finished(self, status, base_total, damage_total, grid_indices):
        self.solve_btn.config(state=tk.NORMAL)
        self.result_info.config(state=tk.NORMAL)
        self.result_info.delete(1.0, tk.END)
        self.result_info.insert(tk.END, f"状态: {status}\n")
        self.result_info.insert(tk.END, f"基础总攻击力: {base_total:.2f}\n")
        self.result_info.insert(tk.END, f"伤害增幅加权值: {damage_total:.2f}\n")
        self.result_info.config(state=tk.DISABLED)
        self.draw_result_grid(grid_indices)

    def _on_solve_error(self, error_msg):
        self.solve_btn.config(state=tk.NORMAL)
        self.result_info.config(state=tk.NORMAL)
        self.result_info.delete(1.0, tk.END)
        self.result_info.insert(tk.END, f"求解错误: {error_msg}")
        self.result_info.config(state=tk.DISABLED)

    def draw_result_grid(self, grid_indices):
        self.result_canvas.delete("all")
        if not self.available_cells:
            return

        min_x = min(x for x, y in self.available_cells)
        max_x = max(x for x, y in self.available_cells)
        min_y = min(y for x, y in self.available_cells)
        max_y = max(y for x, y in self.available_cells)

        cell_size = 40
        margin = 10

        # 先绘制所有格子（填充）
        for y in range(min_y, max_y + 1):
            for x in range(min_x, max_x + 1):
                if (x, y) not in self.available_cells:
                    continue
                x1 = margin + (x - min_x) * cell_size
                y1 = margin + (y - min_y) * cell_size
                x2 = x1 + cell_size
                y2 = y1 + cell_size

                if (x, y) in grid_indices:
                    item_idx = grid_indices[(x, y)]
                    item = self.items[item_idx]
                    color = RARITY_COLORS.get(item["rarity"], "white")
                    self.result_canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")
                else:
                    self.result_canvas.create_rectangle(x1, y1, x2, y2, fill="white", outline="")

        # 再绘制边界，根据相邻物品关系决定粗细
        for y in range(min_y, max_y + 1):
            for x in range(min_x, max_x + 1):
                if (x, y) not in self.available_cells:
                    continue
                x1 = margin + (x - min_x) * cell_size
                y1 = margin + (y - min_y) * cell_size
                x2 = x1 + cell_size
                y2 = y1 + cell_size

                # 检查四个方向是否需要画粗线
                # 上边界
                if y == min_y or (x, y-1) not in self.available_cells:
                    self.draw_edge(x1, y1, x2, y1, 3)
                elif grid_indices.get((x, y)) != grid_indices.get((x, y-1)):
                    self.draw_edge(x1, y1, x2, y1, 3)
                else:
                    self.draw_edge(x1, y1, x2, y1, 1)  # 同一物品内部细线

                # 下边界
                if y == max_y or (x, y+1) not in self.available_cells:
                    self.draw_edge(x1, y2, x2, y2, 3)
                elif grid_indices.get((x, y)) != grid_indices.get((x, y+1)):
                    self.draw_edge(x1, y2, x2, y2, 3)
                else:
                    self.draw_edge(x1, y2, x2, y2, 1)

                # 左边界
                if x == min_x or (x-1, y) not in self.available_cells:
                    self.draw_edge(x1, y1, x1, y2, 3)
                elif grid_indices.get((x, y)) != grid_indices.get((x-1, y)):
                    self.draw_edge(x1, y1, x1, y2, 3)
                else:
                    self.draw_edge(x1, y1, x1, y2, 1)

                # 右边界
                if x == max_x or (x+1, y) not in self.available_cells:
                    self.draw_edge(x2, y1, x2, y2, 3)
                elif grid_indices.get((x, y)) != grid_indices.get((x+1, y)):
                    self.draw_edge(x2, y1, x2, y2, 3)
                else:
                    self.draw_edge(x2, y1, x2, y2, 1)

                # 绘制物品编号
                if (x, y) in grid_indices:
                    item_idx = grid_indices[(x, y)]
                    self.result_canvas.create_text(
                        (x1 + x2) // 2, (y1 + y2) // 2,
                        text=str(item_idx + 1),
                        font=("Arial", 12, "bold")
                    )

        # 调整画布滚动区域
        self.result_canvas.config(scrollregion=self.result_canvas.bbox("all"))

    def draw_edge(self, x1, y1, x2, y2, width):
        self.result_canvas.create_line(x1, y1, x2, y2, fill="black", width=width)


if __name__ == "__main__":
    root = tk.Tk()
    app = BackpackSolverApp(root)
    root.mainloop()