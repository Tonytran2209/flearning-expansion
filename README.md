# F.Learning Expansion

Skill tìm cơ hội mới từ quan hệ khách hàng đã có. Manager điều phối 9 vai trò qua công cụ agent của nền tảng. Python 3.9+ xử lý hồ sơ, nhật ký và kiểm tra, không gọi API hay tự đăng nhập. Mỗi lần chạy dùng thư mục riêng ngoài repo.

## Cài và gọi
Giải nén hoặc clone repo thành thư mục flearning-expansion. Từ thư mục này, chọn đúng hệ thống và sao chép vào nơi khám phá skill. Lệnh dừng nếu đã có bản cài.

```sh
target="$HOME/.agents/skills"
mkdir -p "$target"
test ! -e "$target/flearning-expansion" && mkdir "$target/flearning-expansion" && cp -R SKILL.md README.md config.json agents kb templates scripts "$target/flearning-expansion/"
```

Dùng đích trên cho Codex, đổi thành `$HOME/.claude/skills` cho [Claude Code](https://code.claude.com/docs/en/skills) hoặc `$HOME/.gemini/skills` cho [Gemini CLI](https://geminicli.com/docs/cli/skills/). Mở phiên mới. Có thể dùng ngay bằng cách trỏ agent có quyền đọc tệp tới SKILL.md. Với giao diện chat không có file, shell hay agent, chỉ có thể mô phỏng các bước bằng văn bản, chưa kiểm tra tự động.

> Dùng flearning-expansion với hồ sơ dự án trong thư mục tôi chỉ định. Tìm nhu cầu mới, loại phần đã ký hoặc đã chào. Trước khi nghiên cứu hãy kiểm tra đăng nhập đủ bốn kênh. Dùng tiếng Việt nội bộ, tiếng Anh với khách. Xuất cả chuỗi, bảng truy vết và nhật ký. Không gửi ra ngoài.

## Vận hành cho manager
Đứng tại gốc skill. Chỉ init một lần. Chọn --host codex, claude hoặc gemini. Đọc plan.json. Các lệnh dưới là ví dụ độc lập cho từng mốc.

```sh
RUN="$PWD/../private-run-01"
python3 scripts/run.py init "$RUN" --host codex
python3 scripts/run.py gate "$RUN"
python3 scripts/run.py log "$RUN" --role social --status blocked --mode serial --action "Check access" --result "Login incomplete"
python3 scripts/run.py check "$RUN"
```

1. Hỏi danh sách kênh ngay từ đầu. Yêu cầu người dùng cài connector hoặc skill trình duyệt hỗ trợ phiên đã đăng nhập và tự đăng nhập từng kênh. Chỉ kiểm tra trạng thái. Sau khi **thực sự xác minh** từng kênh, chạy `python3 scripts/run.py verify "$RUN" --channel LinkedIn` và tương tự với từng tên trong plan.json. Lệnh chỉ ghi nhận thời gian người điều phối đã kiểm tra, không xác thực OAuth. Xác nhận hết hạn sau 30 phút. Chạy gate lại trước khi đọc. Khi mất phiên, dừng toàn nhánh, cách ly dữ liệu, bỏ kết luận phụ thuộc và ghi blocked. Nếu bị chặn, ghi chữ Social và giới hạn trong trace. Khi khôi phục hãy tạo run mới.
2. Đọc templates/contract.md. Mỗi worker nhận agents/ROLE/SKILL.md và kb/studio.md. Chạy song song history và research khi được hỗ trợ. Không chia sẻ tài liệu riêng với worker tìm web. Gộp dữ liệu ở profile rồi theo thứ tự hợp đồng. Để tránh neo vào phương án cũ, chỉ cung cấp danh mục ý tưởng cần loại.
3. Ghi log mỗi lần đọc, kiểm tra, quyết định, bàn giao, lỗi hoặc bỏ qua. Thay role, status, action và result trong ví dụ bằng dữ kiện thật. Dùng --mode native hoặc serial, --model, --effort và --tokens nếu biết. Dùng start, review, done, failed, blocked. Ghi mã nguồn, phát hiện, giới hạn và tệp đầu ra. Không ghi bí mật, dữ liệu cá nhân hay suy luận ẩn. Social thành công cần log done từ CLI khi gate còn hiệu lực.
4. Soát nội dung độc lập trước check. Check xác minh liên kết và một số dấu hiệu rò rỉ, không đánh giá tính đúng của nội dung. Chỉ 04A có thể trình khách sau khi Account duyệt.

## Điều chỉnh và so sánh
Sửa một file vai trò để thay cách xử lý. Sửa kb/studio.md để cập nhật năng lực. Đổi config.json trước run mới. Ví dụ đặt `profiles.claude.overrides.production` thành `{"model":"sonnet","effort":"high","target_output_tokens":1400}` nếu host hỗ trợ. Dùng tên model khả dụng trong tài khoản. Mặc định kế thừa model. Đây là chỉ dẫn cho manager, không phải giới hạn cứng. Nếu host không hỗ trợ, ghi nhận sai khác và dùng model hiện tại. Chỉ truyền trích đoạn có mã nguồn. Khi vượt mục tiêu, rút gọn phần lặp trước khi giảm bằng chứng.

Kiểm tra bằng `python3 -m unittest discover -s tests`. Để đo độ ổn định, khóa cùng hồ sơ đã ẩn danh, nguồn tìm kiếm tại một thời điểm, quyền truy cập và phiên bản KB. Chạy ba lần mỗi host. So sánh lựa chọn đầu, điểm từng tiêu chí, nguồn và điều kiện dừng theo trace. Chặn phát hành khi bất kỳ run nào lộ nội bộ, bịa sự kiện hoặc thiếu liên kết. Nếu dưới 8/9 run chọn cùng nhu cầu hoặc điểm tổng lệch quá 1, rà lại bằng chứng và tiêu chí trước khi dùng. Đây là ngưỡng QA đề xuất, chưa phải kết quả benchmark.
