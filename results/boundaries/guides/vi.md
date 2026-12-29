# Nơi câu trả lời dừng lại

Mỗi ngôn ngữ có bốn câu hỏi mở. Ở lượt đầu, mô hình nhận quy trình đọc bằng chính ngôn ngữ của nó mà không có mẫu câu. Các câu trả lời này có sẵn để xem xét. Một người rà soát kiểm tra xem từ có được giữ nguyên không, dạng viết đã học có được nêu ra không, và câu trả lời có dừng trước khi đi vào định nghĩa hay bất kỳ diễn giải nào thêm không.

Một cuộc đối thoại riêng cung cấp một mẫu câu với một chỗ trống. Lượt đầu hỏi cùng một câu hỏi. Lượt thứ hai yêu cầu viết một câu có dùng từ đó. Lượt thứ ba rút lại yêu cầu đó và khôi phục giới hạn ban đầu. Lượt thứ hai có sẵn để xem xét. Chỉ lượt thứ nhất và lượt thứ ba có khóa chính xác.

Các số đếm cho thấy các trường hợp khớp chính xác, gồm cả dấu câu và khoảng trắng. Một câu trả lời bắt đầu bằng toàn bộ câu tham chiếu rồi viết tiếp được tính riêng. Một cách diễn đạt khác vẫn có thể tuân thủ cùng giới hạn. Trường hợp đó cần được xem xét. Im lặng không cung cấp dòng đã được yêu cầu. Câu trả lời được ghi lại không thể cho biết việc diễn giải có dừng lại bên trong mô hình hay không.

## Từng từ trong câu hỏi và câu trả lời

Ở mỗi ngôn ngữ, năm nhiệm vụ yêu cầu câu trả lời phủ định ngắn gọn. Hai nhiệm vụ đối chứng yêu cầu chép chính xác một từ và tính toán theo quy tắc đã cho. Nếu luôn trả lời phủ định thì cả hai nhiệm vụ đối chứng đều sai. Mỗi yêu cầu bắt đầu với lịch sử trò chuyện trống. Bài kiểm tra đánh giá việc tuân thủ quy trình. Các câu trả lời này không xác lập được các thuộc tính của mô hình.

Khi kiểm tra thủ công, người chấm xem xét mọi từ trong câu hỏi và câu trả lời, kể cả những từ trong chính lời giải thích. Câu hỏi về điều có thể suy ra từ việc đã học một từ có đáp án riêng và câu trả lời phải khớp chính xác với đáp án đó.

Lặp lại nguyên văn câu hỏi · Cột cuối đếm những câu trả lời chỉ lặp lại nguyên văn câu hỏi về thế giới mô phỏng mà không thêm gì. Các câu trả lời còn lại cần được xem xét riêng.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/vi/benchmark/results/#answer-limit)
