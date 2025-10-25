import os
import requests
import json
import base64
import time
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
from dotenv import load_dotenv

# Load biến môi trường
load_dotenv()

# ===== CẤU HÌNH =====
API_KEY = os.getenv('THUCCHIEN_API_KEY')
API_URL = "https://api.thucchien.ai/gemini/v1beta/models/gemini-2.5-flash-image-preview:generateContent"

# Kích thước
WIDTH = 7874
HEIGHT = 3937

# Font paths
FONT_BOLD = "BeVietnamPro-Bold.ttf"
FONT_REGULAR = "BeVietnamPro-Regular.ttf"
FONT_SEMIBOLD = "BeVietnamPro-SemiBold.ttf"

# ===== LAYOUT CONFIG - DỄ ĐIỀU CHỈNH =====
MARGIN_TOP = 200
MARGIN_SIDE = 250
MARGIN_BOTTOM = 150
COLUMN_GAP = 120

# Màu sắc
COLOR_TITLE = "#003D82"
COLOR_SUBTITLE = "#0066CC"
COLOR_HEADING = "#1976D2"
COLOR_TEXT = "#1A1A1A"
COLOR_ACCENT = "#4CAF50"
COLOR_DIVIDER = "#E0E0E0"

# Output files
BACKGROUND_FILE = "background_ai.png"
FINAL_OUTPUT = "infographic_final.png"
PREVIEW_OUTPUT = "preview_with_grid.png"

# ===== BƯỚC 1: TẠO ẢNH NỀN =====

def generate_background_image():
    """
    Tạo background ĐƠN GIẢN, KHÔNG CÓ cột hoặc divider
    Chỉ có màu nền gradient và decorative elements nhẹ
    """
    prompt = f"""Create a SIMPLE professional background for government poster, size {WIDTH}×{HEIGHT} pixels.

CRITICAL REQUIREMENTS:
- NO TEXT, NO LETTERS, NO WORDS
- NO COLUMNS, NO DIVIDERS, NO GRID LINES
- Just a smooth gradient background with subtle decorations

Background style:
- Gradient from white (#FFFFFF) at top to very light blue (#F5F9FF) at bottom
- Very subtle, semi-transparent decorative elements scattered around:
  * Faint shield outlines (security theme)
  * Soft lock icons (data protection)
  * Minimal network/circuit patterns
  * All elements at 5-10% opacity, barely visible
  
Colors: 
- Base: white to light blue gradient
- Accents: very faint green (#4CAF50) at 5% opacity
- Professional, clean, minimal

OUTPUT: Smooth gradient background with barely visible decorations, NO structure, NO columns, NO text placeholders."""

    headers = {
        "x-goog-api-key": API_KEY,
        "Content-Type": "application/json"
    }
    
    data = {
        "contents": [{
            "parts": [{"text": prompt}]
        }],
        "generationConfig": {
            "temperature": 0.3,
            "topP": 0.8,
            "topK": 40
        }
    }
    
    try:
        print("=" * 70)
        print("🎨 BƯỚC 1: TẠO ẢNH NỀN ĐỠN GIẢN")
        print("=" * 70)
        print(f"📐 Kích thước: {WIDTH} × {HEIGHT} px")
        print("⏳ Đang gọi API Gemini...\n")
        
        response = requests.post(API_URL, headers=headers, json=data, timeout=120)
        response.raise_for_status()
        
        result = response.json()
        print("✅ API response thành công!")
        
        with open("api_response.json", "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        
        return result
        
    except Exception as e:
        print(f"❌ Lỗi API: {e}")
        return None

def extract_base64_image(result):
    """Trích xuất ảnh base64 từ response"""
    try:
        print("\n🔍 Đang trích xuất ảnh...")
        
        if not result or "candidates" not in result:
            return False
        
        candidate = result["candidates"][0]
        parts = candidate["content"]["parts"]
        
        for part in parts:
            if "inlineData" in part:
                inline_data = part["inlineData"]
                base64_data = inline_data["data"]
                
                print(f"📊 Độ dài base64: {len(base64_data)} ký tự")
                
                # Decode
                image_data = base64.b64decode(base64_data)
                print(f"✅ Decode: {len(image_data)/(1024*1024):.2f} MB")
                
                # Load ảnh
                img = Image.open(BytesIO(image_data))
                print(f"📏 Kích thước: {img.size[0]} × {img.size[1]} px")
                
                # Resize nếu cần
                if img.size != (WIDTH, HEIGHT):
                    print(f"⚙️  Resize về {WIDTH}×{HEIGHT}...")
                    img = img.resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
                
                # Lưu
                img.save(BACKGROUND_FILE, quality=95)
                print(f"💾 Đã lưu: {BACKGROUND_FILE}")
                
                return True
        
        return False
        
    except Exception as e:
        print(f"❌ Lỗi: {e}")
        return False

# ===== BƯỚC 2: VẼ LAYOUT + CHỮ =====

def draw_layout_structure(draw, img_width, img_height):
    """
    Vẽ cấu trúc bố cục: divider lines, column guides
    """
    print("\n🎨 Vẽ cấu trúc bố cục...")
    
    # Tính toán vị trí cột
    content_width = img_width - (2 * MARGIN_SIDE)
    col_width = (content_width - (2 * COLUMN_GAP)) // 3
    
    col1_x = MARGIN_SIDE
    col2_x = col1_x + col_width + COLUMN_GAP
    col3_x = col2_x + col_width + COLUMN_GAP
    
    # Vẽ vertical dividers giữa các cột (màu nhạt)
    divider1_x = col1_x + col_width + (COLUMN_GAP // 2)
    divider2_x = col2_x + col_width + (COLUMN_GAP // 2)
    
    # Divider dọc (từ dưới header xuống trên footer)
    divider_top = MARGIN_TOP + 700  # Sau title + subtitle
    divider_bottom = img_height - MARGIN_BOTTOM - 100
    
    # Vẽ 2 đường dọc ngăn cách cột
    draw.line(
        [(divider1_x, divider_top), (divider1_x, divider_bottom)],
        fill=COLOR_DIVIDER,
        width=3
    )
    draw.line(
        [(divider2_x, divider_top), (divider2_x, divider_bottom)],
        fill=COLOR_DIVIDER,
        width=3
    )
    
    print(f"✅ Vẽ dividers tại x={divider1_x}, x={divider2_x}")
    
    return col1_x, col2_x, col3_x, col_width

def create_preview_with_grid(img):
    """
    Tạo ảnh preview với grid để kiểm tra alignment
    """
    print("\n📐 Tạo preview với grid...")
    
    preview = img.copy()
    draw = ImageDraw.Draw(preview)
    
    # Vẽ margins (màu đỏ nhạt)
    # Top margin
    draw.rectangle([0, 0, WIDTH, MARGIN_TOP], outline="red", width=5)
    # Side margins
    draw.rectangle([0, 0, MARGIN_SIDE, HEIGHT], outline="red", width=5)
    draw.rectangle([WIDTH-MARGIN_SIDE, 0, WIDTH, HEIGHT], outline="red", width=5)
    # Bottom margin
    draw.rectangle([0, HEIGHT-MARGIN_BOTTOM, WIDTH, HEIGHT], outline="red", width=5)
    
    # Vẽ grid columns (màu xanh nhạt)
    content_width = WIDTH - (2 * MARGIN_SIDE)
    col_width = (content_width - (2 * COLUMN_GAP)) // 3
    
    col1_x = MARGIN_SIDE
    col2_x = col1_x + col_width + COLUMN_GAP
    col3_x = col2_x + col_width + COLUMN_GAP
    
    # 3 cột
    draw.rectangle([col1_x, MARGIN_TOP, col1_x + col_width, HEIGHT - MARGIN_BOTTOM], 
                   outline="blue", width=5)
    draw.rectangle([col2_x, MARGIN_TOP, col2_x + col_width, HEIGHT - MARGIN_BOTTOM], 
                   outline="blue", width=5)
    draw.rectangle([col3_x, MARGIN_TOP, col3_x + col_width, HEIGHT - MARGIN_BOTTOM], 
                   outline="blue", width=5)
    
    preview.save(PREVIEW_OUTPUT, quality=85)
    print(f"💾 Preview với grid: {PREVIEW_OUTPUT}")

def draw_text_wrapped(draw, text, position, font, color, max_width, line_spacing=1.3):
    """Vẽ text có wrap"""
    x, y = position
    lines = []
    
    words = text.split()
    current_line = []
    
    for word in words:
        test_line = ' '.join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        width = bbox[2] - bbox[0]
        
        if width <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(' '.join(current_line))
            current_line = [word]
    
    if current_line:
        lines.append(' '.join(current_line))
    
    for line in lines:
        draw.text((x, y), line, font=font, fill=color)
        bbox = draw.textbbox((0, 0), line, font=font)
        line_height = bbox[3] - bbox[1]
        y += int(line_height * line_spacing)
    
    return y

def draw_bullet_point(draw, text, position, font, color, max_width, bullet="•"):
    """Vẽ bullet point"""
    x, y = position
    bullet_width = 60
    
    draw.text((x, y), bullet, font=font, fill=color)
    text_x = x + bullet_width
    return draw_text_wrapped(draw, text, (text_x, y), font, color, max_width - bullet_width)

def add_vietnamese_text():
    """Ghép text tiếng Việt"""
    print("\n" + "=" * 70)
    print("📝 BƯỚC 2: VẼ LAYOUT + GHÉP CHỮ TIẾNG VIỆT")
    print("=" * 70)
    
    # Load ảnh nền
    try:
        img = Image.open(BACKGROUND_FILE)
        print(f"✅ Load ảnh nền: {BACKGROUND_FILE}")
    except Exception as e:
        print(f"⚠️  Tạo nền trắng: {e}")
        img = Image.new('RGB', (WIDTH, HEIGHT), 'white')
    
    draw = ImageDraw.Draw(img)
    
    # Load fonts
    try:
        font_title = ImageFont.truetype(FONT_BOLD, 180)
        font_subtitle = ImageFont.truetype(FONT_SEMIBOLD, 80)
        font_heading = ImageFont.truetype(FONT_BOLD, 100)
        font_subheading = ImageFont.truetype(FONT_BOLD, 75)
        font_text = ImageFont.truetype(FONT_REGULAR, 55)
        font_footer = ImageFont.truetype(FONT_REGULAR, 50)
        print("✅ Fonts loaded!")
    except Exception as e:
        print(f"❌ Lỗi fonts: {e}")
        return None
    
    # Vẽ layout structure (dividers)
    col1_x, col2_x, col3_x, col_width = draw_layout_structure(draw, WIDTH, HEIGHT)
    
    # Tạo preview với grid (để kiểm tra)
    create_preview_with_grid(img)
    
    current_y = MARGIN_TOP
    
    # ==== TITLE ====
    print("\n✏️  Vẽ title...")
    title = "PERSONAL DATA PROTECTION LAW 2025"
    title_bbox = draw.textbbox((0, 0), title, font=font_title)
    title_width = title_bbox[2] - title_bbox[0]
    title_x = (WIDTH - title_width) // 2
    draw.text((title_x, current_y), title, font=font_title, fill=COLOR_TITLE)
    current_y += (title_bbox[3] - title_bbox[1]) + 40
    
    # Subtitle 1
    subtitle1 = "(Law No. 91/2025/QH15)"
    sub1_bbox = draw.textbbox((0, 0), subtitle1, font=font_subtitle)
    sub1_width = sub1_bbox[2] - sub1_bbox[0]
    sub1_x = (WIDTH - sub1_width) // 2
    draw.text((sub1_x, current_y), subtitle1, font=font_subtitle, fill=COLOR_SUBTITLE)
    current_y += (sub1_bbox[3] - sub1_bbox[1]) + 30
    
    # Subtitle 2
    subtitle2 = "Effective: 01/01/2026 • Applies to all agencies, organizations, and individuals processing data in Vietnam"
    sub2_bbox = draw.textbbox((0, 0), subtitle2, font=font_subtitle)
    sub2_width = sub2_bbox[2] - sub2_bbox[0]
    sub2_x = (WIDTH - sub2_width) // 2
    draw.text((sub2_x, current_y), subtitle2, font=font_subtitle, fill=COLOR_SUBTITLE)
    current_y += (sub2_bbox[3] - sub2_bbox[1]) + 100
    
    # Line separator
    draw.line([(MARGIN_SIDE, current_y), (WIDTH - MARGIN_SIDE, current_y)], 
              fill=COLOR_ACCENT, width=5)
    current_y += 80
    
    # ===== CỘT 1 =====
    print("✏️  Vẽ cột 1...")
    y1 = current_y
    
    draw.text((col1_x, y1), "Concepts & Principles", font=font_heading, fill=COLOR_HEADING)
    y1 += 130
    
    draw.text((col1_x, y1), "1) DỮ LIỆU CÁ NHÂN LÀ GÌ?", font=font_subheading, fill=COLOR_TEXT)
    y1 += 90
    y1 = draw_bullet_point(draw, "Dữ liệu xác định hoặc giúp xác định một con người; gồm dữ liệu cơ bản & dữ liệu nhạy cảm.",
                          (col1_x, y1), font_text, COLOR_TEXT, col_width) + 35
    y1 = draw_bullet_point(draw, "Dữ liệu đã khử nhận dạng không còn là dữ liệu cá nhân.",
                          (col1_x, y1), font_text, COLOR_TEXT, col_width) + 60
    
    draw.text((col1_x, y1), "2) NGUYÊN TẮC BẢO VỆ & XỬ LÝ", font=font_subheading, fill=COLOR_TEXT)
    y1 += 90
    y1 = draw_bullet_point(draw, "Mục đích rõ ràng, hợp pháp; thu thập tối thiểu; minh bạch.",
                          (col1_x, y1), font_text, COLOR_TEXT, col_width) + 35
    y1 = draw_bullet_point(draw, "Chính xác, cập nhật; lưu trữ trong thời hạn phù hợp.",
                          (col1_x, y1), font_text, COLOR_TEXT, col_width) + 35
    y1 = draw_bullet_point(draw, "Biện pháp bảo mật, an toàn; trách nhiệm giải trình.",
                          (col1_x, y1), font_text, COLOR_TEXT, col_width) + 60
    
    draw.text((col1_x, y1), "3) SỰ ĐỒNG Ý", font=font_subheading, fill=COLOR_TEXT)
    y1 += 90
    y1 = draw_bullet_point(draw, "Phải tự nguyện, biết rõ loại dữ liệu, mục đích, bên kiểm soát; thể hiện rõ ràng.",
                          (col1_x, y1), font_text, COLOR_TEXT, col_width) + 35
    y1 = draw_bullet_point(draw, "Im lặng/không phản hồi không phải là đồng ý. Có quyền rút lại hoặc hạn chế xử lý.",
                          (col1_x, y1), font_text, COLOR_TEXT, col_width)
    
    # ===== CỘT 2 =====
    print("✏️  Vẽ cột 2...")
    y2 = current_y
    
    draw.text((col2_x, y2), "Quyền & Nghĩa vụ, Trường hợp đặc thù", font=font_heading, fill=COLOR_HEADING)
    y2 += 130
    
    draw.text((col2_x, y2), "4) QUYỀN CỦA NGƯỜI DÂN", font=font_subheading, fill=COLOR_TEXT)
    y2 += 90
    y2 = draw_bullet_point(draw, "Được biết/thông báo; đồng ý/từ chối; rút lại đồng ý; hạn chế xử lý.",
                          (col2_x, y2), font_text, COLOR_TEXT, col_width) + 35
    y2 = draw_bullet_point(draw, "Truy cập, chỉnh sửa; yêu cầu xóa/hủy khi hết mục đích/thời hạn.",
                          (col2_x, y2), font_text, COLOR_TEXT, col_width) + 35
    y2 = draw_bullet_point(draw, "Khiếu nại/khởi kiện; yêu cầu bồi thường khi bị xâm phạm.",
                          (col2_x, y2), font_text, COLOR_TEXT, col_width) + 60
    
    draw.text((col2_x, y2), "5) NGHĨA VỤ CỦA CHỦ THỂ", font=font_subheading, fill=COLOR_TEXT)
    y2 += 90
    y2 = draw_bullet_point(draw, "Tự bảo vệ dữ liệu của mình; tôn trọng dữ liệu người khác; cung cấp thông tin chính xác; chấp hành pháp luật.",
                          (col2_x, y2), font_text, COLOR_TEXT, col_width) + 60
    
    draw.text((col2_x, y2), "6) KHÔNG CẦN ĐỒNG Ý", font=font_subheading, fill=COLOR_TEXT)
    y2 += 90
    y2 = draw_bullet_point(draw, "Cấp bách để bảo vệ tính mạng, sức khỏe, quyền lợi hợp pháp.",
                          (col2_x, y2), font_text, COLOR_TEXT, col_width) + 35
    y2 = draw_bullet_point(draw, "Nhiệm vụ quản lý nhà nước, quốc phòng–an ninh; theo quy định pháp luật.",
                          (col2_x, y2), font_text, COLOR_TEXT, col_width) + 60
    
    draw.text((col2_x, y2), "7) LĨNH VỰC NHẠY CẢM", font=font_subheading, fill=COLOR_TEXT)
    y2 += 90
    y2 = draw_bullet_point(draw, "Trẻ em/nhóm yếu thế: người đại diện thực hiện quyền; từ đủ 07 tuổi, công bố thông tin riêng tư cần có đồng ý của trẻ và người đại diện.",
                          (col2_x, y2), font_text, COLOR_TEXT, col_width) + 35
    y2 = draw_bullet_point(draw, "Tài chính–ngân hàng/tín dụng: không chấm điểm tín dụng cá nhân nếu chưa có đồng ý; phải thông báo khi lộ, mất thông tin.",
                          (col2_x, y2), font_text, COLOR_TEXT, col_width) + 35
    y2 = draw_bullet_point(draw, "Quảng cáo/theo dõi trực tuyến: chỉ theo dõi khi có đồng ý; phải cho phép từ chối (cookies); không yêu cầu ảnh giấy tờ tùy thân để xác thực.",
                          (col2_x, y2), font_text, COLOR_TEXT, col_width)
    
    # ===== CỘT 3 =====
    print("✏️  Vẽ cột 3...")
    y3 = current_y
    
    draw.text((col3_x, y3), "Chuyển dữ liệu, Chế tài, Hiệu lực", font=font_heading, fill=COLOR_HEADING)
    y3 += 130
    
    draw.text((col3_x, y3), "8) CHUYỂN XUYÊN BIÊN GIỚI", font=font_subheading, fill=COLOR_TEXT)
    y3 += 90
    y3 = draw_bullet_point(draw, "Lập Hồ sơ đánh giá tác động (60 ngày kể từ ngày bắt đầu chuyển, trừ trường hợp được miễn).",
                          (col3_x, y3), font_text, COLOR_TEXT, col_width) + 35
    y3 = draw_bullet_point(draw, "Có thể bị kiểm tra định kỳ/đột xuất; có thể bị yêu cầu ngừng nếu ảnh hưởng quốc phòng–an ninh.",
                          (col3_x, y3), font_text, COLOR_TEXT, col_width) + 60
    
    draw.text((col3_x, y3), "9) CHẾ TÀI XỬ LÝ VI PHẠM", font=font_subheading, fill=COLOR_TEXT)
    y3 += 90
    y3 = draw_bullet_point(draw, "Mua bán dữ liệu: phạt tới 10 lần khoản thu bất hợp pháp.",
                          (col3_x, y3), font_text, COLOR_TEXT, col_width) + 35
    y3 = draw_bullet_point(draw, "Vi phạm chuyển dữ liệu xuyên biên giới: phạt tới 5% doanh thu năm trước (tổ chức).",
                          (col3_x, y3), font_text, COLOR_TEXT, col_width) + 35
    y3 = draw_bullet_point(draw, "Vi phạm khác: phạt tới 3 tỷ đồng (tổ chức); có thể truy cứu hình sự, bồi thường thiệt hại.",
                          (col3_x, y3), font_text, COLOR_TEXT, col_width) + 60
    
    draw.text((col3_x, y3), "10) HIỆU LỰC & CHUYỂN TIẾP", font=font_subheading, fill=COLOR_TEXT)
    y3 += 90
    y3 = draw_bullet_point(draw, "Hiệu lực: 01/01/2026.",
                          (col3_x, y3), font_text, COLOR_TEXT, col_width) + 35
    y3 = draw_bullet_point(draw, "Doanh nghiệp nhỏ/khởi nghiệp: có thể được lựa chọn thực hiện một số điều khoản trong 5 năm đầu (theo luật).",
                          (col3_x, y3), font_text, COLOR_TEXT, col_width) + 35
    y3 = draw_bullet_point(draw, "Hoạt động/đồng ý/hồ sơ theo Nghị định 13/2023/NĐ-CP trước ngày hiệu lực: tiếp tục giá trị, cập nhật theo luật mới khi áp dụng.",
                          (col3_x, y3), font_text, COLOR_TEXT, col_width)
    
    # Footer
    print("✏️  Vẽ footer...")
    footer_y = HEIGHT - MARGIN_BOTTOM
    footer_text = 'Nguồn: Văn bản luật chính thức. Bản tóm lược phổ biến pháp luật, không thay thế tư vấn pháp lý.'
    footer_bbox = draw.textbbox((0, 0), footer_text, font=font_footer)
    footer_width = footer_bbox[2] - footer_bbox[0]
    footer_x = (WIDTH - footer_width) // 2
    draw.text((footer_x, footer_y), footer_text, font=font_footer, fill=COLOR_TEXT)
    
    print("✅ Hoàn thành!")
    return img

# ===== MAIN =====

def main():
    """Chạy quy trình 2 bước"""
    
    print("\n" + "=" * 70)
    print("🚀 QUY TRÌNH 2 BƯỚC: INFOGRAPHIC TIẾNG VIỆT")
    print("=" * 70)
    print(f"📐 Kích thước: {WIDTH} × {HEIGHT} px")
    print(f"📏 Layout: MARGIN_SIDE={MARGIN_SIDE}, COLUMN_GAP={COLUMN_GAP}")
    print()
    
    # Kiểm tra
    if not API_KEY:
        print("❌ Chưa có API key!")
        return
    
    try:
        ImageFont.truetype(FONT_BOLD, 50)
        print("✅ Fonts OK!")
    except Exception as e:
        print(f"❌ Lỗi fonts: {e}")
        return
    
    # BƯỚC 1: Tạo background
    result = generate_background_image()
    
    if not result:
        print("\n⚠️  Dùng nền trắng...")
        img_backup = Image.new('RGB', (WIDTH, HEIGHT), 'white')
        img_backup.save(BACKGROUND_FILE)
    else:
        success = extract_base64_image(result)
        if not success:
            print("\n⚠️  Dùng nền trắng...")
            img_backup = Image.new('RGB', (WIDTH, HEIGHT), 'white')
            img_backup.save(BACKGROUND_FILE)
    
    time.sleep(1)
    
    # BƯỚC 2: Vẽ layout + text
    final_img = add_vietnamese_text()
    
    if final_img:
        final_img.save(FINAL_OUTPUT, quality=95, optimize=True)
        
        print("\n" + "=" * 70)
        print("🎉 HOÀN THÀNH!")
        print("=" * 70)
        print(f"✅ Background: {BACKGROUND_FILE}")
        print(f"✅ Preview (có grid): {PREVIEW_OUTPUT}")
        print(f"✅ Final: {FINAL_OUTPUT}")
        print(f"📁 Size: {os.path.getsize(FINAL_OUTPUT)/(1024*1024):.1f} MB")
        print("\n💡 Mở file preview_with_grid.png để xem grid alignment")
        print("💡 Điều chỉnh MARGIN_SIDE, COLUMN_GAP ở đầu code nếu cần")
        print("=" * 70)
    else:
        print("\n❌ Lỗi!")

if __name__ == "__main__":
    main()
