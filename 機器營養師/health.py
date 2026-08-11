import streamlit as st
import pandas as pd
import random
import os
import plotly.express as px

st.set_page_config(page_title="個人健康營養助手", page_icon="🥗", layout="wide")
st.title("🥗 智能飲食管家與線上菜單 (升級版)")

DATA_FILE = "menu_database.csv"

# ==========================================
# 核心機制：讀取/初始化永久資料庫
# ==========================================
if "menu_data" not in st.session_state:
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE)
        st.session_state.menu_data = df.to_dict('records')
    else:
        st.session_state.menu_data = [
            {"餐點名稱": "藜麥雞肉燥飯", "類別": "主食 (葷食)", "熱量 (kcal)": 380, "蛋白質 (g)": 25, "脂肪 (g)": 8, "碳水 (g)": 50},
            {"餐點名稱": "清燉番茄牛肉冬粉", "類別": "主食 (葷食)", "熱量 (kcal)": 350, "蛋白質 (g)": 28, "脂肪 (g)": 10, "碳水 (g)": 35},
            {"餐點名稱": "破布子清蒸鯛魚片", "類別": "主食 (葷食)", "熱量 (kcal)": 220, "蛋白質 (g)": 35, "脂肪 (g)": 5, "碳水 (g)": 5},
            {"餐點名稱": "蒜香涼拌瘦肉片", "類別": "主食 (葷食)", "熱量 (kcal)": 280, "蛋白質 (g)": 30, "脂肪 (g)": 12, "碳水 (g)": 8},
            {"餐點名稱": "薑絲豬血清湯", "類別": "配菜/湯品", "熱量 (kcal)": 80, "蛋白質 (g)": 10, "脂肪 (g)": 2, "碳水 (g)": 3},
            {"餐點名稱": "蒜炒高纖紅莧菜", "類別": "配菜/點心", "熱量 (kcal)": 65, "蛋白質 (g)": 3, "脂肪 (g)": 4, "碳水 (g)": 6},
            {"餐點名稱": "古早味烤地瓜", "類別": "配菜/點心", "熱量 (kcal)": 150, "蛋白質 (g)": 2, "脂肪 (g)": 0, "碳水 (g)": 35},
            {"餐點名稱": "柴魚蔥花涼拌豆腐", "類別": "配菜/點心", "熱量 (kcal)": 120, "蛋白質 (g)": 12, "脂肪 (g)": 6, "碳水 (g)": 4},
            {"餐點名稱": "鮮榨柳橙汁 (保留果肉)", "類別": "飲品", "熱量 (kcal)": 110, "蛋白質 (g)": 2, "脂肪 (g)": 0, "碳水 (g)": 26},
            {"餐點名稱": "蘋果芹菜纖維飲 (無奶類)", "類別": "飲品", "熱量 (kcal)": 95, "蛋白質 (g)": 1, "脂肪 (g)": 0, "碳水 (g)": 22}
        ]
        pd.DataFrame(st.session_state.menu_data).to_csv(DATA_FILE, index=False)

if "target_calories" not in st.session_state:
    st.session_state.target_calories = 2000

# 建立分頁
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 生理數值計算", "🎲 動態無盡菜單", "📱 互動線上菜單", 
    "🍹 機能飲品吧台", "🍝 義式解碼器", "📝 今日飲食追蹤"
])

# ==========================================
# 分頁 1：生理數值計算
# ==========================================
with tab1:
    st.header("1. 每日總熱量與目標攝取計算")
    col1, col2, col3 = st.columns(3)
    with col1:
        gender = st.radio("性別", ["男", "女"], horizontal=True)
        age = st.number_input("年齡", min_value=1, max_value=100, value=25)
        weight = st.number_input("體重 (kg)", min_value=30.0, value=65.0)
    with col2:
        height = st.number_input("身高 (cm)", min_value=100.0, value=170.0)
        activity = st.selectbox("活動程度", ["久坐", "輕度", "中度", "高度", "極高"])
    with col3:
        goal = st.radio("健康目標", ["減脂 (熱量赤字)", "維持體重", "增肌 (熱量盈餘)"])

    bmr = 10 * weight + 6.25 * height - 5 * age + (5 if gender == "男" else -161)
    act_dict = {"久坐": 1.2, "輕度": 1.375, "中度": 1.55, "高度": 1.725, "極高": 1.9}
    tdee = bmr * act_dict[activity]

    if goal == "減脂 (熱量赤字)":
        target_calories = tdee - 300
        delta_val = "-300 kcal"
    elif goal == "增肌 (熱量盈餘)":
        target_calories = tdee + 300
        delta_val = "+300 kcal"
    else:
        target_calories = tdee
        delta_val = "0 kcal"

    st.divider()
    res_c1, res_c2, res_c3 = st.columns(3)
    res_c1.metric("基礎代謝 (BMR)", f"{int(bmr)} kcal")
    res_c2.metric("每日總消耗 (TDEE)", f"{int(tdee)} kcal")
    res_c3.metric("🎯 建議每日攝取", f"{int(target_calories)} kcal", delta=delta_val, delta_color="inverse" if goal == "減脂 (熱量赤字)" else "normal")
    st.session_state.target_calories = target_calories

# ==========================================
# 分頁 2：動態無盡菜單
# ==========================================
with tab2:
    st.header("2. 🎲 每日驚喜：台式無盡餐盤")
    
    col_diet, col_ban = st.columns([1, 2])
    with col_diet:
        diet_type = st.radio("選擇飲食習慣", ["葷食", "素食"], horizontal=True)
    with col_ban:
        all_ingredients = ["雞胸肉", "鯛魚片", "虱目魚柳", "瘦豬肉片", "傳統豆腐", "毛豆", "在地地瓜", "糙米飯", "地瓜葉", "紅莧菜 (補血)", "苦瓜", "青椒"]
        banned_items = st.multiselect("🚫 有什麼不吃的嗎？(排除食材)", all_ingredients)
    
    cooking_styles = ["清蒸", "乾煎", "水煮", "滷製", "蒜炒", "涼拌"]
    
    def filter_ban(items):
        filtered = [i for i in items if i not in banned_items]
        return filtered if filtered else items
        
    carbs = filter_ban(["在地地瓜", "糙米飯", "冬粉", "南瓜", "玉米", "五穀米"])
    veggies = filter_ban(["地瓜葉", "空心菜", "紅莧菜 (補血)", "高麗菜", "絲瓜", "白蘿蔔", "苦瓜", "青椒"])
    
    if diet_type == "葷食":
        proteins = filter_ban(["雞胸肉", "鯛魚片", "虱目魚柳", "瘦豬肉片", "鮮蝦", "牛腱肉"])
    else:
        proteins = filter_ban(["傳統豆腐", "生豆包", "毛豆", "豆干", "黑豆"])

    if st.button("✨ 隨機生成今日餐盤"):
        shopping_items = []
        for meal in ["午餐", "晚餐"]:
            p = random.choice(proteins)
            c = random.choice(carbs)
            v = random.choice(veggies)
            s = random.choice(cooking_styles)
            
            st.success(f"🍱 **{meal}**：{s}{p} 🥗 佐 {v} 🍚 配 {c}")
            shopping_items.extend([p, c, v])
            
            meal_target = st.session_state.get('target_calories', 2000) / 3
            p_gram = (meal_target * 0.3) / 4
            c_gram = (meal_target * 0.4) / 4
            
            st.info(f"💡 **{meal}份量建議**：\n"
                    f"- **{p}**：約 {int(p_gram)}g (約一個手掌大小)\n"
                    f"- **{c}**：約 {int(c_gram)}g (約一個拳頭大小)\n"
                    f"- **{v}**：建議至少兩份 (約兩手捧起的量)")
            
        st.session_state.shopping_list = list(set(shopping_items))
        
    if "shopping_list" in st.session_state:
        st.divider()
        st.subheader("🛒 本日專屬超市採買清單")
        st.code("\n".join(f"□ {item}" for item in st.session_state.shopping_list))
        st.caption("您可以直接複製上方清單到手機備忘錄喔！")

# ==========================================
# 分頁 3：互動線上菜單
# ==========================================
with tab3:
    st.header("3. 📱 互動式線上菜單總覽")
    
    with st.expander("➕ 點此新增專屬餐點"):
        with st.form("add_meal_form"):
            new_name = st.text_input("餐點名稱")
            new_category = st.selectbox("類別", [
                "主食 (輕食)", "主食 (葷食)", "主食 (素食)", "主食 (義式)", "主食 (日式)", 
                "配菜/湯品", "配菜/點心", "飲品", "健康宵夜"
            ])
            
            col_c, col_p, col_f, col_carb = st.columns(4)
            with col_c: new_cal = st.number_input("熱量 (kcal)", min_value=0, value=150)
            with col_p: new_pro = st.number_input("蛋白質 (g)", min_value=0, value=5)
            with col_f: new_fat = st.number_input("脂肪 (g)", min_value=0, value=2)
            with col_carb: new_carb = st.number_input("碳水 (g)", min_value=0, value=20)
            
            submitted = st.form_submit_button("💾 儲存至菜單")
            
            if submitted:
                if new_name.strip() == "":
                    st.error("⚠️ 請記得填寫餐點名稱喔！")
                else:
                    new_item = {"餐點名稱": new_name, "類別": new_category, "熱量 (kcal)": new_cal, "蛋白質 (g)": new_pro, "脂肪 (g)": new_fat, "碳水 (g)": new_carb}
                    st.session_state.menu_data.append(new_item)
                    pd.DataFrame(st.session_state.menu_data).to_csv(DATA_FILE, index=False)
                    st.toast(f"✅ 「{new_name}」已成功儲存！", icon='🎉')

    st.divider()
    st.write("💡 **小提示**：您可以直接在下方表格中**雙擊修改**數值，選取最左側可**刪除**整列。完成後記得按下「儲存修改」。")
    
    df = pd.DataFrame(st.session_state.menu_data)
    
    edited_df = st.data_editor(
        df, 
        num_rows="dynamic", 
        use_container_width=True,
        column_config={
            "熱量 (kcal)": st.column_config.NumberColumn("熱量 (kcal)", min_value=0, max_value=2000, step=10)
        }
    )
    
    if st.button("💾 儲存菜單修改"):
        st.session_state.menu_data = edited_df.to_dict('records')
        edited_df.to_csv(DATA_FILE, index=False)
        st.toast('菜單已成功更新與儲存！', icon='✅')

# ==========================================
# 分頁 4：機能飲品吧台 (完整還原)
# ==========================================
with tab4:
    st.header("4. 🍹 在地蔬果無盡飲品吧")
    st.write("點擊按鈕，由系統根據台灣在地當季蔬果隨機調配！**保證不含優酪乳。**")
    
    tw_bases = ["清爽過濾水", "無糖在地豆漿", "燕麥奶", "天然椰子水", "無糖綠茶", "阿里山烏龍茶"]
    tw_fruits = ["大樹鳳梨", "燕巢芭樂", "屏東檸檬", "古坑柳橙", "埔里百香果", "愛文芒果", "巨峰葡萄"]
    tw_veggies = ["高纖大黃瓜", "清甜絲瓜", "有機菠菜", "甜菜根", "胡蘿蔔", "芹菜"]
    tw_extras = ["奇亞籽", "在地蜂蜜", "寒天凍", "枸杞", "薑黃"]

    if st.button("🎲 隨機調配一杯在地機能飲"):
        b = random.choice(tw_bases)
        f = random.sample(tw_fruits, 1)[0]
        v = random.sample(tw_veggies, 1)[0]
        e = random.choice(tw_extras)
        
        drink_name = f"{f}配{v}之{e}特調"
        
        st.subheader(f"今日推薦：{drink_name}")
        st.markdown(f"""
        * **液體基底**：{b}
        * **在地水果**：{f}
        * **在地蔬菜**：{v}
        * **健康加強**：{e}
        """)
        
        st.session_state.last_drink = {"餐點名稱": drink_name, "類別": "飲品", "熱量 (kcal)": random.randint(90, 130), "蛋白質 (g)": 2, "脂肪 (g)": 1, "碳水 (g)": 25}

    if "last_drink" in st.session_state:
        if st.button("💾 覺得這組合不錯？存入菜單"):
            st.session_state.menu_data.append(st.session_state.last_drink)
            pd.DataFrame(st.session_state.menu_data).to_csv(DATA_FILE, index=False)
            st.balloons()
            st.toast("已存入資料庫！", icon="🍹")

# ==========================================
# 分頁 5：義式解碼器 (完整還原)
# ==========================================
with tab5:
    st.header("5. 🍝 義式美食「健康化」解碼器")
    
    italian_decoder = {
        "羅勒青醬義大利麵": {
            "破解名稱": "毛豆核桃青醬櫛瓜麵",
            "脂肪替換": "用『毛豆泥 + 少量核桃』取代大量橄欖油與松子，大幅降低油脂並提升植物性蛋白。",
            "碳水替換": "用『櫛瓜麵條』或『全麥義大利麵』取代精緻白麵條，增加膳食纖維。",
            "預估熱量下降": "約減少 350 大卡",
            "新營養素": {"熱量": 320, "蛋白質": 18, "脂肪": 12, "碳水": 35}
        },
        "濃郁白醬奶油燉飯": {
            "破解名稱": "燕麥奶野菇花椰菜燉飯",
            "脂肪替換": "用『無糖燕麥奶 + 嫩豆腐』打成泥取代鮮奶油，保留濃郁滑順的口感但去除了飽和脂肪。",
            "碳水替換": "用『白花椰菜米 + 少量糙米』取代白米，熱量直接砍半，且不會引起血糖劇烈波動。",
            "預估熱量下降": "約減少 400 大卡",
            "新營養素": {"熱量": 280, "蛋白質": 15, "脂肪": 8, "碳水": 40}
        },
        "美式炸薯條": {
            "破解名稱": "香草氣炸無油帶皮地瓜條",
            "脂肪替換": "完全捨棄油炸，改用『氣炸鍋烘烤』，僅噴灑極少許初榨橄欖油增加酥脆度。",
            "碳水替換": "用『帶皮地瓜』取代馬鄰薯，地瓜屬於低 GI 食物，且帶皮吃能攝取豐富纖維，對腸道超級友善。",
            "預估熱量下降": "約減少 250 大卡",
            "新營養素": {"熱量": 180, "蛋白質": 3, "脂肪": 4, "碳水": 35}
        }
    }

    target_meal = st.selectbox("🎯 請選擇你想破解的罪惡美食：", list(italian_decoder.keys()))
    
    if st.button("🪄 啟動健康化解碼"):
        result = italian_decoder[target_meal]
        
        st.subheader(f"✨ 破解成功！您的新選擇是：【{result['破解名稱']}】")
        col_fat, col_carb = st.columns(2)
        with col_fat:
            st.error("🩸 **降脂策略**")
            st.write(result["脂肪替換"])
        with col_carb:
            st.warning("🌾 **優質碳水策略**")
            st.write(result["碳水替換"])
            
        st.success(f"📉 **減脂效益**：與傳統做法相比，{result['預估熱量下降']}！")
        
        st.session_state.decoded_meal = {
            "餐點名稱": result['破解名稱'],
            "類別": "主食 (義式破解版)",
            "熱量 (kcal)": result['新營養素']["熱量"],
            "蛋白質 (g)": result['新營養素']["蛋白質"],
            "脂肪 (g)": result['新營養素']["脂肪"],
            "碳水 (g)": result['新營養素']["碳水"]
        }

    st.divider()
    if "decoded_meal" in st.session_state:
        if st.button("💾 將破解版食譜存入我的線上菜單"):
            st.session_state.menu_data.append(st.session_state.decoded_meal)
            pd.DataFrame(st.session_state.menu_data).to_csv(DATA_FILE, index=False)
            st.balloons()
            st.toast(f"✅ 「{st.session_state.decoded_meal['餐點名稱']}」已加入菜單！", icon="🍝")

# ==========================================
# 分頁 6：今日飲食追蹤
# ==========================================
with tab6:
    st.header("📝 6. 今日飲食追蹤與檢視")
    
    menu_options = [item["餐點名稱"] for item in st.session_state.menu_data]
    
    if menu_options:
        st.write("請從你的線上菜單中，選擇今天已經吃下的食物：")
        selected_meals = st.multiselect("今日已食用的餐點", menu_options)
        
        if selected_meals:
            total_cal = total_pro = total_fat = total_carb = 0
            for meal_name in selected_meals:
                item_data = next((item for item in st.session_state.menu_data if item["餐點名稱"] == meal_name), None)
                if item_data:
                    total_cal += item_data["熱量 (kcal)"]
                    total_pro += item_data["蛋白質 (g)"]
                    total_fat += item_data["脂肪 (g)"]
                    total_carb += item_data["碳水 (g)"]
            
            st.divider()
            col_chart, col_progress = st.columns([1, 1.5])
            
            with col_chart:
                st.subheader("三大營養素比例")
                macro_df = pd.DataFrame({
                    "營養素": ["蛋白質", "脂肪", "碳水化合物"],
                    "克數": [total_pro, total_fat, total_carb]
                })
                fig = px.pie(macro_df, values="克數", names="營養素", hole=0.4, color="營養素",
                             color_discrete_map={"蛋白質":"#636EFA", "脂肪":"#EF553B", "碳水化合物":"#00CC96"})
                st.plotly_chart(fig, use_container_width=True)
                
            with col_progress:
                st.subheader("今日熱量達標狀況")
                target = st.session_state.target_calories
                
                progress_val = min(total_cal / target, 1.0)
                
                if total_cal > target:
                    st.error(f"⚠️ 已超標！目前攝取：{total_cal} kcal / 目標：{int(target)} kcal")
                    st.progress(1.0)
                else:
                    st.success(f"✅ 控制良好！目前攝取：{total_cal} kcal / 目標：{int(target)} kcal")
                    st.progress(progress_val)
                    
                st.markdown(f"""
                **各項數據加總：**
                * 🥩 蛋白質：**{total_pro} g**
                * 🧈 脂肪：**{total_fat} g**
                * 🍚 碳水：**{total_carb} g**
                """)
    else:
        st.info("您的菜單資料庫目前是空的，請先至「互動線上菜單」新增餐點。")
