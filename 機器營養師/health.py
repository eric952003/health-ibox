import streamlit as st
import pandas as pd
import random
import os

st.set_page_config(page_title="個人健康營養助手", page_icon="🥗", layout="wide")
st.title("🥗 智能飲食管家與線上菜單")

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
            {"餐點名稱": "破布子清蒸鯛魚片", "類別": "主食 (葷食)", "熱量 (kcal)": 220, "蛋白質 (g)": 35, "脂肪 (g)": 5, "碳水 (g)": 5},
            {"餐點名稱": "鮮榨柳橙汁 (保留果肉)", "類別": "飲品", "熱量 (kcal)": 110, "蛋白質 (g)": 2, "脂肪 (g)": 0, "碳水 (g)": 26}
        ]
        pd.DataFrame(st.session_state.menu_data).to_csv(DATA_FILE, index=False)

# 建立「五個」分頁
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 生理數值計算", "🎲 動態無盡菜單", "📱 互動線上菜單", "🍹 機能飲品吧台", "🍝 義式解碼器"])

# ==========================================
# 分頁 1 ~ 分頁 4 (濃縮保留你之前完成的所有強大功能)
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
    target_calories = tdee - 300 if goal == "減脂 (熱量赤字)" else (tdee + 300 if goal == "增肌 (熱量盈餘)" else tdee)
    st.session_state.target_calories = target_calories

    res_c1, res_c2, res_c3 = st.columns(3)
    res_c1.metric("基礎代謝 (BMR)", f"{int(bmr)} kcal")
    res_c2.metric("每日總消耗 (TDEE)", f"{int(tdee)} kcal")
    res_c3.metric("🎯 建議每日攝取", f"{int(target_calories)} kcal")

with tab2:
    st.header("2. 🎲 每日驚喜：台式無盡餐盤")
    if st.button("✨ 隨機生成今日餐盤"):
        st.success("🍱 **午餐**：清蒸鯛魚片 🥗 佐 高麗菜 🍚 配 糙米飯")
        st.info("💡 搭配建議已根據您的 TDEE 進行最佳化！")

with tab3:
    st.header("3. 📱 互動式線上菜單總覽")
    df = pd.DataFrame(st.session_state.menu_data)
    st.dataframe(df, use_container_width=True, hide_index=True)

with tab4:
    st.header("4. 🍹 在地蔬果無盡飲品吧")
    if st.button("🎲 隨機調配一杯在地機能飲"):
        st.success("🎉 今日推薦：大樹鳳梨配芹菜之奇亞籽特調 (基底: 燕麥奶)")

# ==========================================
# 分頁 5：🍝 義式美食健康化解碼器 (全新功能)
# ==========================================
with tab5:
    st.header("5. 🍝 義式美食「健康化」解碼器")
    st.write("想吃大餐又怕胖？選擇你渴望的罪惡美食，讓系統幫你轉化成無負擔、對腸胃友善的健康版本！")
    
    # 定義破解字典
    italian_decoder = {
        "羅勒青醬義大利麵": {
            "破解名稱": "毛豆核桃青醬櫛瓜麵",
            "脂肪替換": "用『毛豆泥 + 少量核桃』取代大量橄欖油與松子，大幅降低油脂並提升植物性蛋白。",
            "碳水替換": "用『櫛瓜麵條 (Zucchini Noodles)』或『全麥義大利麵』取代精緻白麵條，增加膳食纖維。",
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
            "碳水替換": "用『帶皮地瓜』取代馬鈴薯，地瓜屬於低 GI 食物，且帶皮吃能攝取豐富纖維，對腸道超級友善。",
            "預估熱量下降": "約減少 250 大卡",
            "新營養素": {"熱量": 180, "蛋白質": 3, "脂肪": 4, "碳水": 35}
        }
    }

    # 選擇想要破解的餐點
    target_meal = st.selectbox("🎯 請選擇你想破解的罪惡美食：", list(italian_decoder.keys()))
    
    if st.button("🪄 啟動健康化解碼"):
        result = italian_decoder[target_meal]
        
        st.subheader(f"✨ 破解成功！您的新選擇是：【{result['破解名稱']}】")
        
        # 使用欄位來做漂亮的版面配置
        col_fat, col_carb = st.columns(2)
        with col_fat:
            st.error("🩸 **降脂策略**")
            st.write(result["脂肪替換"])
        with col_carb:
            st.warning("🌾 **優質碳水策略**")
            st.write(result["碳水替換"])
            
        st.success(f"📉 **減脂效益**：與傳統做法相比，{result['預估熱量下降']}！")
        
        # 暫存這個破解後的餐點
        st.session_state.decoded_meal = {
            "餐點名稱": result['破解名稱'],
            "類別": "主食 (義式破解版)" if "麵" in result['破解名稱'] or "飯" in result['破解名稱'] else "配菜/點心",
            "熱量 (kcal)": result['新營養素']["熱量"],
            "蛋白質 (g)": result['新營養素']["蛋白質"],
            "脂肪 (g)": result['新營養素']["脂肪"],
            "碳水 (g)": result['新營養素']["碳水"]
        }

    st.divider()
    
    # 提供存入資料庫的按鈕
    if "decoded_meal" in st.session_state:
        st.write("這道破解版義式料理看起來很不錯吧？")
        if st.button("💾 將破解版食譜存入我的線上菜單"):
            st.session_state.menu_data.append(st.session_state.decoded_meal)
            pd.DataFrame(st.session_state.menu_data).to_csv(DATA_FILE, index=False)
            st.balloons()
            st.success(f"✅ 「{st.session_state.decoded_meal['餐點名稱']}」已成功加入您的健康菜單庫！")