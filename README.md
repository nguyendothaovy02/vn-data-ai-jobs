# Thị trường việc làm Data / AI / ML tại Việt Nam

Thu thập và phân tích tin tuyển dụng Data / AI / ML trên các trang tuyển dụng
của Việt Nam, để trả lời: **vị trí nào đang tuyển nhiều, cần kỹ năng gì, người
mới có cơ hội không, và thị trường thay đổi ra sao.**

> Dữ liệu và code chỉ dùng cho mục đích học tập. Chỉ thu thập từ các trang
> cho phép (kiểm tra `robots.txt` và điều khoản trước khi crawl).

## Phạm vi

- Thị trường: Việt Nam
- Nguồn: ITviec, TopDev, VietnamWorks, TopCV
- Nhóm việc: Data Analyst / BI, Data Engineer, Data Scientist, ML Engineer, AI / LLM Engineer

## Câu hỏi nghiên cứu

1. Vị trí Data/AI nào được tuyển nhiều nhất?
2. Mỗi vị trí cần kỹ năng gì?
3. Tỉ lệ tin mở cho intern / fresher / junior theo từng vị trí?
4. Lương, địa điểm, hình thức làm việc?
5. Thay đổi theo thời gian như thế nào?

## Tiến độ

- [ ] Bước 1: dựng project
- [ ] Bước 2: kiểm tra robots.txt / điều khoản, chốt nguồn
- [ ] Bước 3: crawl
- [ ] Bước 4: bỏ trùng, lấy mô tả đầy đủ
- [ ] Bước 5: lọc Data/AI, trích xuất kỹ năng
- [ ] Bước 6: phân loại vai trò, cấp bậc
- [ ] Bước 7: phân tích và biểu đồ

## Cấu trúc

```
crawlers/    mỗi nguồn một crawler
data/        dữ liệu (không đưa lên git)
notebooks/   phân tích
```

## Chạy

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
