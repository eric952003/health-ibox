import streamlit as st
import pandas as pd
import random
import os
import plotly.express as px  # 新增：用於繪製營養素圓餅圖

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
            {"餐點名稱": "蒜炒高纖紅莧菜", "類別": "配菜/點心", "熱量 (kcal)": 65, "蛋白質 (g)": 3, "脂肪 (g)": 4, "碳水 (g)": 6}
        ]
        pd.DataFrame(st.session_state.menu_data).to_csv(DATA_FILE, index=False)

# 初始化 TDEE 目標 (預設 2000，避免第一頁還沒算就去其他頁會報錯)
if "target_calories" not in st.session_state:
    st.session_state.target_calories = 2000

# 建立「六個」分頁 (新增了追蹤分頁)
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📊 生理數值計算", "🎲 動態無盡菜單", "📱 互動線上菜單", 
    "🍹 機能飲品吧台", "🍝 義式解碼器", "📝 今日飲食追蹤"
])

# ==========================================
# 分頁 1：生理數值計算 (維持原樣)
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
# 分頁 2：動態無盡菜單 (升級：黑名單機制 & 採買清單)
# ==========================================
with tab2:
    st.header("2. 🎲 每日驚喜：台式無盡餐盤")
    
    col_diet, col_ban = st.columns([1, 2])
    with col_diet:
        diet_type = st.radio("選擇飲食習慣", ["葷食", "素食"], horizontal=True)
    with col_ban:
        # 新增黑名單機制
        all_ingredients = ["雞胸肉", "鯛魚片", "虱目魚柳", "瘦豬肉片", "傳統豆腐", "毛豆", "在地地瓜", "糙米飯", "地瓜葉", "紅莧菜 (補血)", "苦瓜", "青椒"]
        banned_items = st.multiselect("🚫 有什麼不吃的嗎？(排除食材)", all_ingredients)
    
    cooking_styles = ["清蒸", "乾煎", "水煮", "滷製", "蒜炒", "涼拌"]
    
    # 過濾黑名單
    def filter_ban(items):
        filtered = [i for i in items if i not in banned_items]
        return filtered if filtered else items # 如果全被排除了，就退回原清單避免報錯
        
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
            
        st.session_state.shopping_list = list(set(shopping_items)) # 移除重複食材
        
    # 一鍵採買清單功能
    if "shopping_list" in st.session_state:
        st.divider()
        st.subheader("🛒 本日專屬超市採買清單")
        st.code("\n".join(f"□ {item}" for item in st.session_state.shopping_list))
        st.caption("您可以直接複製上方清單到手機備忘錄喔！")

# ==========================================
# 分頁 3：互動線上菜單 (升級：資料可直接編輯/刪除 + 圖表)
# ==========================================
with tab3:
    st.header("3. 📱 互動式線上菜單總覽")
    st.write("💡 **小提示**：您可以直接在下方表格中**雙擊修改**數值，選取最左側可**刪除**整列。完成後記得按下「儲存修改」。")
    
    df = pd.DataFrame(st.session_state.menu_data)
    
    # 升級為 st.data_editor (支援動態增刪改)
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
# 分頁 4 & 5：維持原樣 (省略以節省空間，請貼上原本的程式碼)
# ==========================================
with tab4:
    st.header("4. 🍹 在地蔬果無盡飲品吧")
    st.write("(此處保留原本分頁4的程式碼)")
    
with tab5:
    st.header("5. 🍝 義式美食「健康化」解碼器")
    st.write("(此處保留原本分頁5的程式碼)")

# ==========================================
# 分頁 6：今日飲食追蹤 (全新功能！)
# ==========================================
with tab6:
    st.header("📝 6. 今日飲食追蹤與檢視")
    
    menu_options = [item["餐點名稱"] for item in st.session_state.menu_data]
    
    if menu_options:
        st.write("請從你的線上菜單中，選擇今天已經吃下的食物：")
        selected_meals = st.multiselect("今日已食用的餐點", menu_options)
        
        if selected_meals:
            # 計算總和
            total_cal = total_pro = total_fat = total_carb = 0
            for meal_name in selected_meals:
                # 從資料庫抓取營養素
                item_data = next((item for item in st.session_state.menu_data if item["餐點名稱"] == meal_name), None)
                if item_data:
                    total_cal += item_data["熱量 (kcal)"]
                    total_pro += item_data["蛋白質 (g)"]
                    total_fat += item_data["脂肪 (g)"]
                    total_carb += item_data["碳水 (g)"]
            
            # 建立圖表與進度區塊
            st.divider()
            col_chart, col_progress = st.columns([1, 1.5])
            
            with col_chart:
                st.subheader("三大營養素比例")
                # 使用 plotly 畫出圓餅圖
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
                
                # 計算進度 (最高 1.0，避免超過 100% 報錯)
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
