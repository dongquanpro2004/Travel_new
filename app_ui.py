import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# Cấu hình trang Streamlit
st.set_page_config(page_title="Travel AI Test Portal", page_icon="✈️", layout="wide")

# URL mặc định của FastAPI (Đảm bảo FastAPI đang chạy)
BASE_URL = "http://127.0.0.1:8000"

st.sidebar.title("✈️ Travel AI - Tester")
st.sidebar.markdown("---")
menu = st.sidebar.radio(
    "CHỌN TÍNH NĂNG CẦN TEST",
    ("1. Lên lịch trình (Itinerary)", 
     "2. Pacing Ngân sách (Budget)", 
     "3. Nhận diện món ăn (Food)", 
     "4. Tìm địa điểm (Vibe Search)")
)

# ==========================================
# 1. GIAO DIỆN LÊN LỊCH TRÌNH
# ==========================================
if menu == "1. Lên lịch trình (Itinerary)":
    st.title("🗺️ Lên Lịch Trình Thông Minh")
    st.write("Test API: `/api/plan-itinerary/`")
    
    with st.form("itinerary_form"):
        col1, col2 = st.columns(2)
        with col1:
            destination = st.text_input("Điểm đến", "Đà Lạt")
            budget = st.number_input("Tổng ngân sách (VNĐ)", min_value=100000, value=5000000, step=500000)
            start_date = st.date_input("Ngày khởi hành", datetime.today())
        with col2:
            num_people = st.number_input("Số người", min_value=1, value=2)
            days = st.number_input("Số ngày đi", min_value=1, value=3)
            preferences = st.text_input("Sở thích", "Thích ăn uống, chụp ảnh chill, ghét ồn ào")
            
        submitted = st.form_submit_button("Tạo Lịch Trình", use_container_width=True)
        
    if submitted:
        with st.spinner("AI đang tính toán lịch trình..."):
            payload = {
                "destination": destination,
                "num_people": int(num_people),
                "budget": int(budget),
                "days": int(days),
                "preferences": preferences,
                "start_date": start_date.strftime("%Y-%m-%d")
            }
            try:
                res = requests.post(f"{BASE_URL}/api/plan-itinerary/", json=payload)
                if res.status_code == 200:
                    data = res.json()
                    st.success("Tạo thành công!")
                    
                    # Trích xuất dữ liệu từ JSON lồng bên trong
                    iti_data = data.get("itinerary", {})
                    
                    if "error" in iti_data:
                        st.error(iti_data["error"])
                    else:
                        st.info(f"**Nhận xét từ AI:** {iti_data.get('general_advice', '')}")
                        st.write(f"**Tổng chi phí dự kiến:** {iti_data.get('total_cost', 0):,} VNĐ")
                        
                        # Hiển thị bảng lịch trình đẹp
                        if "itinerary" in iti_data:
                            df = pd.DataFrame(iti_data["itinerary"])
                            st.table(df)
                        
                        # Hiển thị hành lý
                        if "luggage_checklist" in iti_data:
                            st.write("🎒 **Gợi ý hành lý mang theo:**")
                            for item in iti_data["luggage_checklist"]:
                                st.write(f"- {item}")
                else:
                    st.error(f"Lỗi API: {res.status_code}")
            except Exception as e:
                st.error(f"Không thể kết nối đến Backend: {e}")

# ==========================================
# 2. GIAO DIỆN KIỂM TRA NGÂN SÁCH
# ==========================================
elif menu == "2. Pacing Ngân sách (Budget)":
    st.title("💰 Cảnh Báo Tốc Độ Đốt Tiền")
    st.write("Test API: `/api/check-budget/`")
    
    with st.form("budget_form"):
        col1, col2 = st.columns(2)
        with col1:
            destination = st.text_input("Đang ở (Điểm đến)", "Đà Lạt")
            current_money = st.number_input("Số tiền đã tiêu (VNĐ)", min_value=0, value=3000000, step=100000)
        with col2:
            total_budget = st.number_input("Ngân sách ban đầu (VNĐ)", min_value=100000, value=5000000, step=500000)
            days_remaining = st.number_input("Số ngày còn lại", min_value=1, value=2)
            
        submitted = st.form_submit_button("Kiểm tra ví tiền", use_container_width=True)

    if submitted:
        with st.spinner("Kế toán AI đang phân tích..."):
            payload = {
                "destination": destination,
                "current_money": int(current_money), # Truyền "spent_so_far" vào API (API bạn đang gán current_money = spent_so_far)
                "days_remaining": int(days_remaining),
                "current_plan": {"total_budget": int(total_budget)} # Truyền tạm budget vào dict để backend lấy (theo code của bạn, budget_pacer cần total_budget)
            }
            # Fix logic truyền data khớp với hàm ở backend của bạn
            # Ghi chú: File budget_pacer.py của bạn đang nhận 4 tham số (destination, total_budget, spent_so_far, days_remaining).
            # Trong main.py, API đang truyền: current_money, days_remaining. Bạn cần đảm bảo code logic xử lý khớp nhau nhé.
            
            try:
                res = requests.post(f"{BASE_URL}/api/check-budget/", json=payload)
                if res.status_code == 200:
                    data = res.json().get("advice", {})
                    
                    if "error" in data:
                        st.error(data["error"])
                    else:
                        status = data.get('financial_status', 'Không xác định')
                        if "Báo động đỏ" in status:
                            st.error(f"Trạng thái: {status}")
                        elif "căng" in status.lower():
                            st.warning(f"Trạng thái: {status}")
                        else:
                            st.success(f"Trạng thái: {status}")
                            
                        st.write(f"💸 **Ngân sách cho phép mỗi ngày còn lại:** {data.get('daily_budget_left', 0):,} VNĐ")
                        st.info(f"🗣️ **Lời khuyên AI:** {data.get('ai_advice', '')}")
                        
                        st.write("🛟 **Địa điểm cứu cánh (Rẻ/Free):**")
                        if "saved_suggestions" in data:
                            df_saved = pd.DataFrame(data["saved_suggestions"])
                            st.table(df_saved)
                else:
                    st.error(f"Lỗi API: {res.text}")
            except Exception as e:
                st.error(f"Không thể kết nối đến Backend: {e}")

# ==========================================
# 3. GIAO DIỆN NHẬN DIỆN MÓN ĂN
# ==========================================
elif menu == "3. Nhận diện món ăn (Food)":
    st.title("🍜 AI Travel Lens - Quét Món Ăn")
    st.write("Test API: `/api/predict-food/`")
    
    uploaded_file = st.file_uploader("Tải ảnh món ăn của bạn lên đây", type=["jpg", "jpeg", "png"])
    
    if uploaded_file is not None:
        st.image(uploaded_file, caption="Ảnh bạn tải lên", width=300)
        
        if st.button("🔍 Nhận diện ngay", type="primary"):
            with st.spinner("Đang chạy mô hình CLIP phân tích ảnh..."):
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                try:
                    res = requests.post(f"{BASE_URL}/api/predict-food/", files=files)
                    if res.status_code == 200:
                        data = res.json()
                        
                        if data.get("status") == "rejected":
                            st.warning(data.get("message"))
                            st.write(f"Độ tự tin: {data.get('confidence', 0):.2f}")
                        elif "error" in data:
                            st.error(data["error"])
                        else:
                            st.success(f"Dự đoán: {data.get('vietnamese_name')} (Tự tin: {data.get('confidence', 0):.2f})")
                            st.write(f"**Mô tả:** {data.get('description')}")
                            
                            st.write("📸 **Ảnh tham khảo từ Bing:**")
                            images = data.get("visual_matches", [])
                            if images:
                                cols = st.columns(3)
                                for idx, img_url in enumerate(images):
                                    with cols[idx % 3]:
                                        st.image(img_url, use_container_width=True)
                except Exception as e:
                    st.error(f"Lỗi: {e}")

# ==========================================
# 4. GIAO DIỆN TÌM VIBE
# ==========================================
elif menu == "4. Tìm địa điểm (Vibe Search)":
    st.title("🏞️ Tìm Địa Điểm Theo Vibe Ảnh")
    st.write("Test API: `/api/search_vibe`")
    
    uploaded_file = st.file_uploader("Tải ảnh Vibe (phong cảnh, mood) lên đây", type=["jpg", "jpeg", "png"])
    
    if uploaded_file is not None:
        st.image(uploaded_file, caption="Vibe bạn muốn tìm", width=300)
        
        if st.button("✨ Tìm địa điểm tương tự", type="primary"):
            with st.spinner("Đang quét vector Database để tìm Vibe..."):
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                try:
                    res = requests.post(f"{BASE_URL}/api/search_vibe", files=files)
                    if res.status_code == 200:
                        data = res.json()
                        
                        if "error" in data:
                            st.error(data["error"])
                        else:
                            st.success("Đã tìm thấy các địa điểm có Vibe tương tự!")
                            recs = data.get("suggested_places", {}).get("recommendations", [])
                            
                            if recs and "visual_matches" in recs[0]:
                                matches = recs[0]["visual_matches"]
                                cols = st.columns(4)
                                for idx, match in enumerate(matches):
                                    with cols[idx % 4]:
                                        img_url = match.get("image_url")
                                        page_url = match.get("source_page")
                                        st.image(img_url, use_container_width=True)
                                        st.markdown(f"[🔗 Xem bài viết]({page_url})")
                    else:
                        st.error("Lỗi từ server.")
                except Exception as e:
                    st.error(f"Lỗi: {e}")