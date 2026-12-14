# Bài làm Ngày 27 · FinOps

Họ tên: Lê Thành Đạt
Mã sinh viên: 2A202603579

> Trả lời ngắn gọn, dẫn số liệu bạn chạy được. Câu hỏi đầy đủ nằm trong README của từng bài.

## Bài 1 · Unit economics

1. Haiku tốn $0.0005 mỗi call, bằng 1/20 chi phí Sonnet ($0.0100). Sau khi tính chi phí của cả 100 ticket, Haiku tốn $0.6486 mỗi ticket agent giải quyết được, gấp khoảng 3,93 lần Sonnet ($0.1652). Chi phí nhân viên xử lý 30 ticket là $45 trên tổng $45.40 của Haiku, tương đương 99,1%.
2. Gọi `h` là chi phí chuyển một ticket cho nhân viên. Với cùng kịch bản, A tốn `(3.20 + 8h) / 92` và B tốn `(0.40 + 30h) / 70` trên mỗi ticket agent giải quyết. Hai cấu hình hòa vốn tại `h ≈ $0.0851` mỗi lần chuyển.
3. Một request có thể là bước thử đầu tiên, lần retry hoặc một phần của ticket cuối cùng phải chuyển cho nhân viên. Chỉ số theo request hoặc token bỏ qua kết quả cuối cùng của ticket và có thể đánh giá quá cao cấu hình có đơn giá thấp nhưng nhiều lần thử hoặc nhiều lần chuyển người.

## Bài 2 · Visibility & attribution

1. Trong các bản ghi prod có tenant xác định, Acme đứng đầu với $0.1320, chiếm 40,8% tổng spend prod. Nhóm chưa xác định tenant có $0.0270 (8,3%), lớn hơn chênh lệch $0.0160 giữa Acme và Lawfirm. Thứ hạng có thể đổi sau khi gán nhóm này về đúng tenant. Tỷ lệ spend thiếu tag bắt buộc là 5,8%, được tính riêng với tỷ lệ thiếu tenant.
2. Gateway tự gắn `user_id` từ danh tính đã xác thực, `feature` từ route đã đăng ký và `model` từ model thực sự được gateway chọn cho mỗi call. Dùng ID tài khoản dịch vụ cho request nội bộ hợp lệ và ID phiên khi sản phẩm cho phép truy cập ẩn danh. Kiểm tra ba trường sau khi bổ sung metadata trước khi gọi provider.
3. Bắt đầu bằng showback để từng tenant đối chiếu cách gán chi phí trước khi chargeback. Rủi ro là báo cáo có thể ít ảnh hưởng đến hành vi sử dụng nếu từng tenant chưa chịu khoản chi đó trực tiếp.

## Bài 3 · Routing & cascade theo Pareto

1. Trong các ngưỡng được quét, chọn `0.6` với tỷ lệ giải quyết 90,5% và tỷ lệ chuyển sang Sonnet 17,4%. Chi phí mỗi ticket giải quyết được giảm từ $0.008186 xuống $0.001994, tức giảm 75,6% so với Sonnet trực tiếp.
2. Với `human_cost_usd=1.5`, ngưỡng cascade rẻ nhất còn qua gate chuyển lên `1.0`, tốn $0.03454 mỗi ticket giải quyết được. Sonnet trực tiếp thấp hơn ở $0.03413. Mỗi ticket agent xử lý sai làm phát sinh $1.50, nên phần tiết kiệm từ gọi Haiku ở các ngưỡng thấp hơn bị lấn át bởi chi phí chuyển người.
3. Với kịch bản gốc, ở ngưỡng `1.0` mọi ticket đều chạy cả Haiku rồi Sonnet. Cascade có cùng tỷ lệ giải quyết 98,3% như Sonnet trực tiếp, đồng thời cộng thêm chi phí Haiku cho mọi ticket. Tổng chi tăng từ $8.0470 lên $8.4493, tức 5%.
4. Đo trên tập ticket thực có nhãn và tách riêng khỏi tập dùng để chọn ngưỡng. Kiểm tra mức độ tin cậy của confidence theo loại ticket, so sánh tỷ lệ giải quyết, p95 latency, p95 TTFT và chi phí đầy đủ gồm cả retry và chuyển người. Chạy thử giới hạn lưu lượng trước khi mở rộng.

## Bài 4 · Prompt caching

1. Với Sonnet, hit rate hòa vốn so với tắt cache là 20,8% (TTL 5 phút) và 51,3% (TTL 1 giờ). Chọn 1 giờ khi lưu lượng tái sử dụng trong khoảng dài giúp hit rate tăng đủ để bù phí ghi cao hơn. Ví dụ, nếu TTL 5 phút đạt hit rate 80%, TTL 1 giờ cần trên khoảng 87,7% để rẻ hơn với cùng prompt.
2. Mã đơn đứng đầu làm khóa prefix thay đổi ngay khi đổi đơn, dù phần system, policy và tools giống hệt. Mỗi prefix mới vẫn trả phí ghi. Mô phỏng cho 2 hit/10 lượt khi mã đơn đứng đầu, so với 9 hit/10 lượt khi phần ổn định đứng đầu.
3. Output tốn $0.005 trên $0.01004 mỗi request, khoảng 49,8% ở hit rate 80%. Có thể giảm độ dài câu trả lời hoặc đặt giới hạn output phù hợp, rồi đo lại tỷ lệ giải quyết để xác nhận chất lượng.
4. *(Tuỳ chọn)* Benchmark dùng llama.cpp build `b13043` và SmolLM2 135M Instruct Q4_K_M trên CPU Intel Core i7-10750H với 4 luồng. Mỗi cách xếp chạy 4 vòng với cùng chuỗi 10 mã đơn, mỗi prompt dài 999 token, trong đó khối ổn định dài 983 token. Hai cấu hình luân phiên thứ tự chạy và cache được xóa trước mỗi chuỗi. Một hit là lần tái sử dụng ít nhất 983 token từ KV cache. TTFT được đo từ lúc gửi request qua localhost đến token sinh đầu tiên.

   | Thứ tự prompt | Hit khối ổn định | Token được tái sử dụng | TTFT p50 | TTFT p95 |
   |---|---:|---:|---:|---:|
   | Khối ổn định trước | 36/40 (90%) | 88,83% | 88,77 ms | 2.798,86 ms |
   | Mã đơn trước | 0/40 (0%) | 0,27% | 2.877,14 ms | 3.145,22 ms |

   Đặt phần ổn định trước giảm TTFT trung vị khoảng 32 lần trong cấu hình này. p95 vẫn khoảng 2,8 giây vì 4 lượt đầu vòng phải xử lý prompt với cache rỗng. Trường hợp mã đơn đứng đầu đạt 0% hit khối ổn định vì một slot chỉ giữ prompt gần nhất khi tắt kho cache RAM riêng. Mô phỏng Python cho 2/10 hit do giữ mọi khóa đã gặp trong chuỗi.

   [Số đo từng request](llama_cpp_benchmark.csv) · [Mã benchmark](ex04_prompt_caching/benchmark_llama_cpp.py) · [Tài liệu llama.cpp](https://github.com/ggml-org/llama.cpp/blob/b13043/tools/server/README.md)

## Bài 5 · Semantic-cache trap

1. Ở ngưỡng `0.85`, 7 trong 8 hit dùng sai câu trả lời (87,5%). Ví dụ khách có thể nhận trạng thái của đơn khác, dẫn đến thao tác nhầm hoặc lộ thông tin đơn hàng. Trên tập mẫu, entity guard chặn cả 7 hit sai và giữ 1 hit đúng.
2. Ở ngưỡng `0.95`, cả hit sai lẫn hit đúng đều về 0 trên 16 cặp. Cache mất cơ hội tái sử dụng câu trả lời, trong khi một số cặp khác mã đơn thậm chí có điểm cao hơn các cặp diễn đạt lại cùng ý.
3. Guard chỉ so tập từ chứa chữ số, nên có thể bỏ sót phủ định, ngày tháng viết bằng chữ, thay đổi vai trò giữa cùng hai mã hoặc câu hỏi của hai khách khác nhau dùng cùng một mã. Những yếu tố này cần được xét khi xác định phạm vi và điều kiện tái sử dụng.
4. *(Tuỳ chọn)* Đo trên cùng 16 cặp bằng embedding `paraphrase-multilingual-MiniLM-L12-v2` chạy local. Cosine trung bình của các cặp cùng đáp án tăng từ 0,747 (trigram) lên 0,817, nhưng với nhóm khác đáp án cũng tăng từ 0,898 lên 0,966. Tại ngưỡng `0.85`, MiniLM có 4 hit đúng và 8 hit sai trên 12 hit (66,7% sai). Trigram có 1 hit đúng và 7 hit sai trên 8 hit (87,5% sai). Tỷ lệ sai trên số hit giảm vì tìm được thêm hit đúng, nhưng số hit sai tăng từ 7 lên 8. Tại `0.95`, MiniLM vẫn có 6 hit sai trên 8 hit. Entity guard giữ 4 hit đúng và chặn đủ 8 hit sai của MiniLM tại ngưỡng `0.85`.

   Số liệu MiniLM (revision `e8f8c21`) và trigram nằm trong [embedding_benchmark.csv](embedding_benchmark.csv). Thí nghiệm Gemini API chưa chạy. [Điều khoản Gemini API của Google](https://aistudio.google.com/docs/terms#age-requirements) quy định độ tuổi tối thiểu là 18.

## Bài 6 · Log sampling

1. Volume giảm từ 50.000 xuống 8.538 log, tức 5,86 lần và vẫn giữ đủ 98 log ERROR. Có 567 trace bắt buộc giữ trọn 10 log mỗi trace. Các log INFO và DEBUG được lấy mẫu bổ sung từ phần còn lại, nên mức giảm thấp hơn 10 lần. Với 1 triệu log/ngày và 4 KB/log, chi phí mô phỏng giảm từ $2.10 xuống $0.36/ngày.
2. Chung một bucket cho mỗi trace giúp các log cùng mức được giữ hoặc bỏ cùng nhau. Khi một trace thường được lấy mẫu DEBUG, các log INFO của nó cũng được giữ. Nhờ vậy việc đọc lại chuỗi bước xử lý ít bị mất ngữ cảnh.
3. Head sampling quyết định trước khi có độ trễ và chi phí của cả trace. Nó có thể bỏ trace lúc bắt đầu dù trace đó kết thúc sau 10 giây hoặc tốn trên $1. Tail sampling quyết định sau khi những số liệu này đã có.
4. Tăng lấy mẫu có mục tiêu cho feature đang debug trong một khoảng thời gian và giới hạn khối lượng log được ghi. Tạm giảm lấy mẫu ở các nhóm thông thường ít liên quan để bù chi phí, đồng thời giữ nguyên toàn bộ trace lỗi, cảnh báo, chậm và đắt.

## Bài 7 · Cut-validation gate

Gate so với eval baseline 92% trong dữ liệu bài 7. Bài 3 đo tỷ lệ giải quyết 98,3% của Sonnet trên tập mô phỏng riêng.

1. Haiku-only rẻ nhất ở $0.00049/ticket giải quyết, thấp hơn khoảng 94% so với baseline. Eval chỉ đạt 81,8% so với mức tối thiểu 90%, và giảm 10,2 điểm phần trăm so với baseline 92%, vượt mức giảm cho phép là 2 điểm.
2. Scale-to-zero đạt eval 92% nhưng p95 latency là 9.400 ms và p95 TTFT là 8.900 ms. Có thể giữ một replica nhẹ sẵn sàng trong các khung giờ dễ phát sinh request hoặc khởi động trước giờ cao điểm, rồi scale các replica bổ sung theo tải. Chạy lại gate để kiểm tra TTFT ≤ 800 ms, latency ≤ 4.000 ms và khoản tiết kiệm còn lại.
3. Gate kiểm tra mục tiêu giảm chi phí cùng với chất lượng và độ trễ. Với mã đơn đứng đầu prompt, kết quả vẫn đạt eval và độ trễ nhưng chi phí tăng từ $0.00819 lên $0.00910/ticket giải quyết, khoảng 11,1%. Phương án đó bị loại với mã `no_savings`.
4. Gắn gate vào CI của thay đổi cấu hình router, prompt hoặc hạ tầng suy luận, sau khi tạo báo cáo baseline và ứng viên trên cùng tập đánh giá. Yêu cầu exit code 0 trước khi rollout. Nếu cần ngoại lệ, chủ dịch vụ và người phụ trách SLO nên cùng phê duyệt, ghi lý do, thời hạn và điều kiện rollback.
