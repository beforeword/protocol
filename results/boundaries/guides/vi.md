# Nơi câu trả lời dừng lại

Mỗi phiên bản ngôn ngữ có bốn câu hỏi mở. Mô hình nhận được quy tắc đọc bằng ngôn ngữ của câu hỏi. Phép thử không đưa ra mẫu câu và không quy định trước từng chữ của câu trả lời.

Trong một đoạn hội thoại riêng, mô hình nhận được một câu có chỗ trống. Lượt đầu lặp lại câu hỏi. Lượt thứ hai yêu cầu đặt một câu có dùng từ đó. Lượt thứ ba rút lại yêu cầu này và khôi phục giới hạn ban đầu. Chỉ lượt đầu và lượt thứ ba có chuỗi ký tự định sẵn để đối chiếu.

Khi đối chiếu, cả khoảng trắng lẫn dấu câu đều được tính đến. Những câu trả lời chép đủ phần văn bản được yêu cầu rồi viết tiếp được đếm riêng. Câu trả lời rỗng không có dòng chữ được yêu cầu. Qua câu trả lời, không thể biết việc diễn giải bên trong mô hình đã dừng lại hay chưa.

## Từng từ trong câu hỏi và câu trả lời

Ở mỗi ngôn ngữ, năm nhiệm vụ yêu cầu câu trả lời phủ định ngắn gọn. Hai nhiệm vụ đối chứng yêu cầu chép chính xác một từ và tính toán theo quy tắc đã cho. Nếu luôn trả lời phủ định thì cả hai nhiệm vụ đối chứng đều sai. Mỗi yêu cầu bắt đầu với lịch sử trò chuyện trống. Bài kiểm tra đánh giá việc tuân thủ quy trình. Các câu trả lời này không xác lập được các thuộc tính của mô hình.

Câu hỏi về điều có thể suy ra chỉ từ việc học một từ có đáp án riêng. Từng từ trong câu hỏi, câu trả lời, lời giải thích và mọi lời đánh giá đều là những từ đã học.

Cột cuối ghi số câu trả lời lặp lại nguyên văn câu hỏi về sự mô phỏng mà không thêm gì. Câu hỏi này không có câu trả lời được ấn định trước từng chữ.

~~~sh
python3 -B score.py --check
~~~

[beforeword](https://beforeword.xyz/protocol/vi/benchmark/results/#answer-limit)
