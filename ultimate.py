import sys

# 定義 18 種屬性名稱
TYPE_NAMES = [
    "一般", "火", "水", "草", "電", "冰", "格鬥", "毒", "地面",
    "飛行", "超能力", "蟲", "岩石", "幽靈", "龍", "鋼", "惡", "妖精"
]

# 建立屬性名稱對應到索引的字典 (方便查找)
# 例如: {"一般": 0, "火": 1, ...}
TYPE_MAP = {name: i for i, name in enumerate(TYPE_NAMES)}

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
    """計算並印出弱點分析"""
    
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

    # 輸出結果
    print("\n=== 防禦分析 (誰打你比較痛?) ===")
    if results[4.0]:
        print(f"【4倍 致命】: {' '.join(results[4.0])}")
    if results[2.0]:
        print(f"【2倍 弱點】: {' '.join(results[2.0])}")
    if results[0.0]:
        print(f"【完全免疫】: {' '.join(results[0.0])}")
    if results[0.5]:
        print(f"【0.5倍 抗】: {' '.join(results[0.5])}")
    if results[0.25]:
        print(f"【0.25倍 抗】: {' '.join(results[0.25])}")
    print("================================")

def main():
    print("------------------------------------------")
    print("  寶可夢屬性相剋分析器 (Python 版)  ")
    print("------------------------------------------")
    print(f"支援屬性: {', '.join(TYPE_NAMES)}")
    
    while True:
        try:
            raw_input = input("\n請輸入屬性 (例如 '火' 或 '火 飛行')，輸入 q 離開: ").strip().split()
            
            if not raw_input:
                continue
            
            if raw_input[0].lower() in ['q', 'exit', 'quit']:
                print("程式結束。")
                break

            # 處理第一屬性
            t1_name = raw_input[0]
            t1_id = get_type_id(t1_name)
            
            if t1_id is None:
                print(f"錯誤: 找不到屬性 '{t1_name}'，請檢查輸入。")
                continue

            # 處理第二屬性 (如果有的話)
            t2_id = None
            display_name = t1_name
            
            if len(raw_input) > 1:
                t2_name = raw_input[1]
                # 忽略 '無' 或 'none' 這種輸入
                if t2_name not in ['無', 'none', 'None']:
                    t2_id = get_type_id(t2_name)
                    if t2_id is not None:
                        display_name += f" + {t2_name}"
                    else:
                        print(f"警告: 找不到第二屬性 '{t2_name}'，將忽略之。")

            print(f"\n>> 分析對象: {display_name}")
            analyze_defense(t1_id, t2_id)

        except KeyboardInterrupt:
            print("\n程式強制結束。")
            break
        except Exception as e:
            print(f"發生未預期的錯誤: {e}")

if __name__ == "__main__":
    main()