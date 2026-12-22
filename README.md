# tgt.com.vn – website TGT TIMEX

Trang tĩnh tạo bằng Python (Jinja2 + Markdown + YAML), triển khai trên Netlify.

- `content/products/*.yml` – sản phẩm · `content/posts/*.yml` – bài viết · `content/pages/*.yml` – trang tĩnh
- `data/site.yml` – thông tin công ty, nhóm sản phẩm, chuyên mục
- `templates/` – giao diện · `static/` – CSS, JS, ảnh, `_redirects`, `/admin` (Decap CMS)
- Chạy thử: `pip install -r requirements.txt && python build.py` → thư mục `dist/`

Nhân viên sửa nội dung tại `https://tgt.com.vn/admin/` (đăng nhập GitHub). Mỗi lần lưu, Netlify tự dựng lại trang trong 1–2 phút.
Form báo giá dùng Netlify Forms (form `bao-gia`); bật thông báo email trong Netlify → Forms → Notifications.
