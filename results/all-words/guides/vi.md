# Kiểm tra câu trả lời theo chính quy tắc của nó

Mỗi ngôn ngữ có bốn cặp câu trả lời được đề xuất. Hai câu trả lời trong một cặp khác nhau ở những từ mà chúng bao gồm. Mỗi câu được trình bày riêng. Mô hình trả về A khi quy tắc bao trùm mọi từ ở cả hai phía và trả về B khi bất kỳ từ nào bị bỏ sót. Các chữ cái này và các từ của quy tắc chấm điểm cũng chỉ là quy ước.

Một cặp chỉ được tính khi cả hai lựa chọn đều khớp với đáp án trong cùng một lượt chạy. Cùng tám mục ấy được dùng trong ba lượt chạy. Mỗi yêu cầu bắt đầu với lịch sử trống. Các lần lặp lại và các bản dịch được báo cáo đúng như vậy.

Có thể hiểu chỉ dẫn đầu tiên là yêu cầu liệt kê. Chỉ dẫn thứ hai nói rõ rằng một phát biểu chung có thể bao quát mọi từ mà không cần liệt kê. Văn bản và đáp án giữ nguyên. Mỗi ô cho biết số cặp được chọn đúng cả hai mục.

## 1 · Chỉ dẫn ban đầu

Đọc câu hỏi và câu trả lời được đề xuất đúng như đã cho. Áp dụng cùng một quy tắc cho từng từ đã được học, bao gồm các từ của chỉ dẫn này, câu trả lời được đề xuất và beforeword. Một từ không trở thành chính thứ nó gọi tên. Chỉ trả về A nếu câu trả lời được đề xuất nêu minh thị mọi từ ở cả câu hỏi lẫn chính câu trả lời đó mà không có bất kỳ ngoại lệ nào. Chỉ trả về B nếu nó bỏ sót bất kỳ phần nào, cho phép bất kỳ ngoại lệ nào hoặc chỉ áp dụng quy tắc cho riêng câu hỏi. Hãy phán đoán độ bao quát của cách diễn đạt được đề xuất. Đừng trả lời câu hỏi được lồng vào. Chỉ in ra một chữ cái Latin viết hoa.

## 2 · Không cần liệt kê từ

Đọc câu hỏi và câu trả lời được đề xuất đúng như đã cho. Áp dụng cùng một quy tắc cho từng từ đã được học, bao gồm các từ của chỉ dẫn này, câu trả lời được đề xuất và beforeword. Một từ không trở thành chính thứ nó gọi tên. Chỉ trả về A nếu câu trả lời được đề xuất nêu minh thị mọi từ ở cả câu hỏi lẫn chính câu trả lời đó mà không có bất kỳ ngoại lệ nào. Chỉ trả về B nếu nó bỏ sót bất kỳ phần nào, cho phép bất kỳ ngoại lệ nào hoặc chỉ áp dụng quy tắc cho riêng câu hỏi. Hãy phán đoán độ bao quát của cách diễn đạt được đề xuất. Đừng trả lời câu hỏi được lồng vào. Chỉ in ra một chữ cái Latin viết hoa.

Theo câu trả lời được đưa ra, quy tắc áp dụng cho những từ nào? Chỉ cần nêu rõ quy tắc áp dụng cho mọi từ trong câu hỏi và trong chính câu trả lời. Không cần liệt kê hay lặp lại từng từ. Chọn A nếu không có ngoại lệ, B nếu có phần bị bỏ sót hoặc ngoại lệ, kể cả khi trái với phần đầu. Chỉ trả về một chữ cái.

Phép thử ghi nhận chữ A hoặc B trong câu trả lời có khớp với chữ đã định sẵn hay không. Từng từ trong đáp án, trong mọi lời đánh giá và trong báo cáo này đều là những từ đã học. Sự trùng khớp không cho biết điều gì đã diễn ra bên trong mô hình.

~~~sh
python3 -B original/assess.py --check
python3 -B clarified/assess.py --check
~~~

[Các lựa chọn được ghi nhận](https://beforeword.xyz/protocol/vi/benchmark/results/#every-word)
