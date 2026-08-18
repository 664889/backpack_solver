from ortools.sat.python import cp_model

PERCENT_SCALE = 1000

RARITY_TO_BASE_1CELL = {
    "绿": 1, "蓝": 2, "紫": 4, "金": 8, "红": 16,
    "green": 1, "blue": 2, "purple": 4, "gold": 8, "red": 16,
}
CELL_INCREMENT = 1


def _build_model(available_cells, items, require_full):
    """
    构建 CP-SAT 模型，返回 model, placements, base_total_expr, damage_total_expr
    """
    avail_set = set(available_cells)
    if not avail_set:
        raise ValueError("available_cells 不能为空")

    model = cp_model.CpModel()

    # ---------- 枚举放置 ----------
    placements = []
    for s, item in enumerate(items):
        min_dx = min(dx for dx, dy in item["cells"])
        min_dy = min(dy for dx, dy in item["cells"])
        shifted_cells = [(dx - min_dx, dy - min_dy) for dx, dy in item["cells"]]

        for x0, y0 in avail_set:
            cells = []
            ok = True
            for dx, dy in shifted_cells:
                x, y = x0 + dx, y0 + dy
                if (x, y) not in avail_set:
                    ok = False
                    break
                if (x, y) not in cells:
                    cells.append((x, y))
            if ok:
                var = model.NewBoolVar(f"place_{s}_{x0}_{y0}")
                placements.append({
                    "s": s,
                    "x0": x0,
                    "y0": y0,
                    "cells": set(cells),
                    "var": var,
                    "attr": item["attr"],
                    "base_attack": item["base_attack"],
                    "is_attacker": item["is_attacker"],
                })

    # 覆盖约束
    for (x, y) in avail_set:
        cover = [p["var"] for p in placements if (x, y) in p["cells"]]
        if require_full:
            model.Add(sum(cover) == 1)
        else:
            model.Add(sum(cover) <= 1)

    # 强制每个物品实例恰好放置一次
    for s, item in enumerate(items):
        model.Add(sum(p["var"] for p in placements if p["s"] == s) == 1)

    # ---------- 邻接判断辅助 ----------
    def has_adjacent(p1, p2):
        for (x, y) in p1["cells"]:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + dx, y + dy) in p2["cells"]:
                    return True
        return False

    # ---------- 基础数值邻接 ----------
    adj_base_vars = {}
    for i in range(len(placements)):
        for j in range(i + 1, len(placements)):
            p1, p2 = placements[i], placements[j]
            s1, s2 = p1["s"], p2["s"]
            if s1 == s2:
                continue  # 同一物品的不同放置不可能同时选中
            if p1["attr"] != p2["attr"]:
                continue
            if p1["cells"] & p2["cells"]:
                continue
            if not has_adjacent(p1, p2):
                continue
            if (items[s1]["buff_int"] > 0 or items[s1]["self_int"] > 0 or
                items[s2]["buff_int"] > 0 or items[s2]["self_int"] > 0):
                adj = model.NewBoolVar(f"adj_base_{i}_{j}")
                model.Add(adj <= p1["var"])
                model.Add(adj <= p2["var"])
                model.Add(adj >= p1["var"] + p2["var"] - 1)
                adj_base_vars[(i, j)] = adj

    # ---------- 伤害邻接 ----------
    adj_damage_vars = {}
    for i in range(len(placements)):
        for j in range(i + 1, len(placements)):
            p1, p2 = placements[i], placements[j]
            s1, s2 = p1["s"], p2["s"]
            if s1 == s2:
                continue  # 同上
            if p1["attr"] != p2["attr"]:
                continue
            if p1["cells"] & p2["cells"]:
                continue
            if not has_adjacent(p1, p2):
                continue
            if (items[s1]["damage_buff_int"] > 0 or items[s1]["damage_self_int"] > 0 or
                items[s2]["damage_buff_int"] > 0 or items[s2]["damage_self_int"] > 0):
                adj = model.NewBoolVar(f"adj_damage_{i}_{j}")
                model.Add(adj <= p1["var"])
                model.Add(adj <= p2["var"])
                model.Add(adj >= p1["var"] + p2["var"] - 1)
                adj_damage_vars[(i, j)] = adj

    # ---------- 构建基础总攻击力表达式 ----------
    base_total_expr = 0
    for i, p in enumerate(placements):
        base_attack_i = p["base_attack"]
        s_i = p["s"]
        base_bonus_i = 0

        for (a, b), adj in adj_base_vars.items():
            if a == i or b == i:
                other = b if a == i else a
                s_other = placements[other]["s"]
                base_bonus_i += items[s_other]["buff_int"] * adj

        adj_count_i = sum(adj for (a, b), adj in adj_base_vars.items() if a == i or b == i)
        base_bonus_i += items[s_i]["self_int"] * adj_count_i

        # 注意：基础攻击力必须乘以放置变量 var，否则会变成常数项
        base_total_expr += base_attack_i * PERCENT_SCALE * p["var"] + base_attack_i * base_bonus_i

    # ---------- 构建伤害总加成表达式 ----------
    damage_total_expr = 0
    for i, p in enumerate(placements):
        base_i = p["base_attack"]  # 对于非攻击型物品，此值代表其基础输出（如治疗量）
        s_i = p["s"]
        bonus_i = 0

        for (a, b), adj in adj_damage_vars.items():
            if a == i or b == i:
                other = b if a == i else a
                s_other = placements[other]["s"]

                # 攻击型物品享受邻居的 damage_buff_percent
                if p["is_attacker"] and items[s_other]["damage_buff_int"] > 0:
                    bonus_i += items[s_other]["damage_buff_int"] * adj

                # 任何物品只要自身有 damage_self_percent，就享受相邻同属性加成
                if items[s_i]["damage_self_int"] > 0:
                    bonus_i += items[s_i]["damage_self_int"] * adj

        damage_total_expr += base_i * bonus_i

    return model, placements, base_total_expr, damage_total_expr


def solve_backpack(available_cells, items, require_full=False, time_limit=30, mode='two_stage'):
    # ---------- 预处理物品 ----------
    for item in items:
        cells = item["cells"]
        num_cells = len(set(cells))
        item["num_cells"] = num_cells

        if "base_attack" not in item:
            if "rarity" not in item or item["rarity"] not in RARITY_TO_BASE_1CELL:
                raise ValueError(f"物品 {item.get('name', '?')} 缺少 base_attack 或 rarity 无效")
            rarity_base = RARITY_TO_BASE_1CELL[item["rarity"]]
            item["base_attack"] = rarity_base * ((num_cells + 1) * CELL_INCREMENT)

        item["base_attack"] = int(item["base_attack"])
        item["buff_int"] = int(round(item.get("buff_percent", 0) * PERCENT_SCALE))
        item["self_int"] = int(round(item.get("self_percent", 0) * PERCENT_SCALE))
        item["damage_buff_int"] = int(round(item.get("damage_buff_percent", 0) * PERCENT_SCALE))
        item["damage_self_int"] = int(round(item.get("damage_self_percent", 0) * PERCENT_SCALE))
        item["is_attacker"] = item.get("is_attacker", True)

    if mode == 'weighted':
        # ---------- 单阶段加权目标 ----------
        BIG_WEIGHT = 10**6
        model, placements, base_total_expr, damage_total_expr = _build_model(available_cells, items, require_full)
        model.Maximize(base_total_expr * BIG_WEIGHT + damage_total_expr)

        solver = cp_model.CpSolver()
        solver.parameters.num_workers = 8
        solver.parameters.max_time_in_seconds = time_limit
        status = solver.Solve(model)

        if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            print("无可行解:", solver.StatusName(status))
            return solver.StatusName(status), None, None, None

        best_base_val = int(solver.Value(base_total_expr))
        best_damage_val = int(solver.Value(damage_total_expr))
        print(f"[单阶段] 基础总攻击力最优值: {best_base_val / PERCENT_SCALE:.2f}")
        print(f"[单阶段] 伤害增幅加权值: {best_damage_val / PERCENT_SCALE:.2f}")

        # 提取解
        grid_indices = {}
        for p in placements:
            if solver.Value(p["var"]):
                s = p["s"]
                for x, y in p["cells"]:
                    grid_indices[(x, y)] = s

        # 输出网格（与两阶段相同）
        min_x = min(x for x, y in available_cells)
        max_x = max(x for x, y in available_cells)
        min_y = min(y for x, y in available_cells)
        max_y = max(y for x, y in available_cells)

        print("\n最终摆放方案（### 不可用，· 空格）：")
        for y in range(min_y, max_y + 1):
            row = []
            for x in range(min_x, max_x + 1):
                if (x, y) not in available_cells:
                    row.append(" ### ")
                elif (x, y) in grid_indices:
                    row.append(f"{grid_indices[(x, y)]:5d}")
                else:
                    row.append("  ·  ")
            print(" | ".join(row))

        final_base = best_base_val / PERCENT_SCALE
        final_damage = best_damage_val / PERCENT_SCALE
        print(f"\n基础总攻击力: {final_base:.2f}")
        print(f"伤害增幅加权值: {final_damage:.2f}（次要参考）")
        print(f"status: {solver.StatusName(status)}")
        return solver.StatusName(status), final_base, final_damage, grid_indices

    else:
        # ---------- 原有两阶段代码 ----------

        # ---------- 第一阶段：最大化基础总攻击力 ----------
        model1, placements1, base_expr1, _ = _build_model(available_cells, items, require_full)
        model1.Maximize(base_expr1)

        solver1 = cp_model.CpSolver()
        solver1.parameters.num_workers = 8
        solver1.parameters.max_time_in_seconds = time_limit

        status1 = solver1.Solve(model1)
        if status1 not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            print("无可行解:", solver1.StatusName(status1))
            return status1, None

        best_base_val = int(solver1.ObjectiveValue())
        print(f"[阶段1] 基础总攻击力最优值: {best_base_val / PERCENT_SCALE:.2f}")

        # ---------- 第二阶段：重新构建模型，固定基础最优，最大化伤害 ----------
        model2, placements2, base_expr2, damage_expr2 = _build_model(available_cells, items, require_full)
        model2.Add(base_expr2 == best_base_val)   # 固定基础最优值
        model2.Maximize(damage_expr2)

        solver2 = cp_model.CpSolver()
        solver2.parameters.num_workers = 8
        solver2.parameters.max_time_in_seconds = time_limit

        status2 = solver2.Solve(model2)
        if status2 not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            print("第二阶段优化失败，使用第一阶段结果")
            solver, placements = solver1, placements1
            best_damage_val = 0
        else:
            solver, placements = solver2, placements2
            best_damage_val = int(solver2.ObjectiveValue())
            print(f"[阶段2] 伤害增幅加权值: {best_damage_val / PERCENT_SCALE:.2f}")

        # ---------- 输出最终方案 ----------
        grid_indices = {}
        for p in placements:
            if solver.Value(p["var"]):
                s = p["s"]
                for x, y in p["cells"]:
                    grid_indices[(x, y)] = s

        min_x = min(x for x, y in available_cells)
        max_x = max(x for x, y in available_cells)
        min_y = min(y for x, y in available_cells)
        max_y = max(y for x, y in available_cells)

        print("\n最终摆放方案（### 不可用，· 空格）：")
        for y in range(min_y, max_y + 1):
            row = []
            for x in range(min_x, max_x + 1):
                if (x, y) not in available_cells:
                    row.append(" ### ")
                elif (x, y) in grid_indices:
                    row.append(f"{grid_indices[(x, y)]:5d}")
                else:
                    row.append("  ·  ")
            print(" | ".join(row))

        final_base = best_base_val / PERCENT_SCALE
        final_damage = best_damage_val / PERCENT_SCALE
        print(f"\n基础总攻击力: {final_base:.2f}")
        print(f"伤害增幅加权值: {final_damage:.2f}（次要参考）")
        print(f"status1: {solver.StatusName(status1)}")
        print(f"status2: {solver.StatusName(status2)}")

        return solver.StatusName(status2), final_base, final_damage, grid_indices


# ==================== 测试 ====================
if __name__ == "__main__":
    available_cells = [
        (0,0), (1,0), (2,0), (3,0),
        (0,1), (1,1), (2,1), (3,1),
        (0,2), (1,2),
        (0,3), (1,3),
        (0,4), (1,4), (2,4), (3,4)
    ]

    items = [
        {
            "name": "红火剑",
            "attr": "火",
            "rarity": "红",
            "cells": [(0,0), (1,0), (0,1), (1,1), (2,0)],
            "max_copies": 3,
            "buff_percent": 0.08,
            "self_percent": 0.0,
            "damage_buff_percent": 0.0,
            "damage_self_percent": 0.0,
            "is_attacker": True,
        },
        {
            "name": "绿土块",
            "attr": "土",
            "rarity": "绿",
            "cells": [(0,0)],
            "max_copies": 10,
            "buff_percent": 0.0,
            "self_percent": 0.0,
            "damage_buff_percent": 0.0,
            "damage_self_percent": 0.0,
            "is_attacker": True,
        },
    ]

    solve_backpack(available_cells, items, require_full=False, time_limit=30)