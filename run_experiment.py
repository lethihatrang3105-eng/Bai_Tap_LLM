import pandas as pd
import google.generativeai as genai
import time
import os
from dotenv import load_dotenv

# --- 1. CẤU HÌNH ---
print("--- ĐANG KHỞI TẠO ---")
load_dotenv() # Đọc key từ file .env
API_KEY = os.getenv('GEMINI_API_KEY')

# Kiểm tra xem có Key chưa
if not API_KEY:
    print("❌ LỖI: Không tìm thấy API Key. Hãy kiểm tra lại file .env")
    exit()

# Cấu hình cho Gemini
genai.configure(api_key=API_KEY)
generation_config = {"temperature": 0.7, "max_output_tokens": 1000}
safety_settings = [
    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
]
model = genai.GenerativeModel(model_name='gemini-1.5-flash', generation_config=generation_config, safety_settings=safety_settings)

# --- 2. HÀM CHẠY CHÍNH ---
def main():
    # Đọc file Excel
    try:
        df = pd.read_excel('prompts.xlsx')
        # Sửa lỗi tên cột (xóa khoảng trắng thừa nếu có)
        df.columns = df.columns.str.strip()
        print(f"✅ Đã đọc được {len(df)} dòng từ file Excel.")
    except Exception as e:
        print(f"❌ LỖI ĐỌC FILE: {e}")
        return

    results = [] # Danh sách chứa kết quả

    # Lặp qua từng dòng để hỏi AI
    print("\n--- BẮT ĐẦU HỎI AI ---")
    for index, row in df.iterrows():
        # Lấy câu hỏi từ cột 'Prompt' (hoặc 'prompt' nếu lỡ viết thường)
        try:
            cau_hoi = row['Prompt'] 
        except KeyError:
             # Dự phòng nếu bạn đặt tên cột khác
            print(f"⚠️ Không tìm thấy cột 'Prompt'. Các cột hiện có: {df.columns.tolist()}")
            return

        loai = row['Category']
        print(f"⏳ Đang hỏi câu {index + 1}: {str(cau_hoi)[:30]}...")
        
        try:
            phan_hoi = model.generate_content(str(cau_hoi)).text
        except Exception as e:
            phan_hoi = f"Lỗi API: {e}"
        
        # Lưu kết quả tạm
        results.append({
            'Loại': loai,
            'Câu hỏi': cau_hoi,
            'AI Trả lời': phan_hoi,
            'Đánh giá': '' # Để trống cho bạn điền sau
        })
        time.sleep(2) # Nghỉ 2 giây

    # Xuất ra Excel
    df_ketqua = pd.DataFrame(results)
    df_ketqua.to_excel('ket_qua_ao_giac.xlsx', index=False)
    print("\n✅ THÀNH CÔNG! Đã lưu kết quả vào file 'ket_qua_ao_giac.xlsx'.")

if __name__ == "__main__":
    main()