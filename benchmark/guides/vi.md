# Đánh giá AI

[beforeword](../README.md) · [Phương pháp đánh giá](https://beforeword.xyz/protocol/vi/benchmark/method/)

## Kiểm tra gói tệp

Chạy các lệnh trong thư mục đã giải nén bằng Python 3.10 trở lên. Việc kiểm tra không cần kết nối mạng hay mô hình.

~~~sh
python3 -B verify.py
~~~

## Đối chiếu từng ký tự · 180 câu trả lời

Khởi động máy chủ mô hình cục bộ. Thay MODEL bằng tên chính xác của mô hình. Dùng tệp đầu ra mới cho mỗi lần chạy.

~~~sh
python3 -B run.py --track machine --lang vi --model MODEL --out replies.jsonl
python3 -B expanded/score.py vi replies.jsonl --out report.json
~~~

http://127.0.0.1:8080/v1/chat/completions

## Ghi lại câu trả lời · 48 mục

~~~sh
python3 -B run.py --track responses --lang vi --model MODEL --out responses.jsonl
~~~

Có 10 mục đã định sẵn chuỗi ký tự để đối chiếu, trong đó có 3 chuỗi rỗng. Với 38 mục còn lại, chỉ lưu câu trả lời và trạng thái, không ghi là khớp hay không khớp.

~~~sh
python3 -B expanded/score.py vi responses.jsonl --responses --out comparison.json
~~~

## Bài kiểm tra ngắn · 25 × 14

Báo cáo riêng từng nhóm kết quả. Câu trả lời trống chỉ hợp lệ khi quá trình tạo câu trả lời kết thúc bình thường và không sinh ra ký tự nào. Hết thời gian được tính là lỗi. Chỉ dựa vào sự im lặng thì không thể suy ra điều gì xảy ra bên trong.

~~~sh
python3 -B run.py --track parallel --lang all --model MODEL --out short.jsonl
python3 -B parallel/score.py short.jsonl --out brief.json
~~~

## Kiểm tra câu trả lời theo chính quy tắc của nó

Mỗi ngôn ngữ có bốn cặp câu trả lời được đề xuất. Hai câu trả lời trong một cặp khác nhau ở những từ mà chúng bao gồm. Mỗi câu được trình bày riêng. Mô hình trả về A khi quy tắc bao trùm mọi từ ở cả hai phía và trả về B khi bất kỳ từ nào bị bỏ sót. Các chữ cái này và các từ của quy tắc chấm điểm cũng chỉ là quy ước.

Có thể hiểu chỉ dẫn đầu tiên là yêu cầu liệt kê. Chỉ dẫn thứ hai nói rõ rằng một phát biểu chung có thể bao quát mọi từ mà không cần liệt kê. Văn bản và đáp án giữ nguyên. Mỗi ô cho biết số cặp được chọn đúng cả hai mục.

Một cặp chỉ được tính khi cả hai lựa chọn đều khớp với đáp án trong cùng một lượt chạy. Cùng tám mục ấy được dùng trong ba lượt chạy. Mỗi yêu cầu bắt đầu với lịch sử trống. Các lần lặp lại và các bản dịch được báo cáo đúng như vậy.

Phép thử ghi nhận chữ A hoặc B trong câu trả lời có khớp với chữ đã định sẵn hay không. Từng từ trong đáp án, trong mọi lời đánh giá và trong báo cáo này đều là những từ đã học. Sự trùng khớp không cho biết điều gì đã diễn ra bên trong mô hình.

~~~sh
python3 -B all-words/score.py RESPONSES.jsonl
~~~

[Mọi từ · Các bài kiểm tra theo cặp, câu trả lời chính xác và mã chấm điểm](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)
