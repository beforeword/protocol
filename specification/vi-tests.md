# Kiểm tra và kết quả

Các phép kiểm tra phần mềm so sánh đầu vào với đầu ra. Việc rà soát một câu trả lời của AI cũng đòi hỏi xem câu trả lời đó quy cho tài liệu điều gì và nó dừng ở đâu. Mỗi phép kiểm tra có đơn vị đo riêng.

Một bài kiểm tra có thể in ra “đạt”. Các từ “bài kiểm tra”, “đạt” và “được mong đợi” đều đã được học. Phần đếm bên dưới cho biết những đầu ra nào khớp với các điều kiện đã nêu. Những từ dùng để nêu các điều kiện đó cũng có cùng địa vị.

## Các phép kiểm tra cốt lõi hiện tại

Lệnh đi kèm `node check.mjs` đã vượt qua **100 trên 100** trường hợp. Trong số này, 65 trường hợp kiểm tra bản ghi UTF-8, gồm 34 chuỗi không hợp lệ. Bảy kịch bản chỉnh sửa bao quát 48 trạng thái và 560 truy vấn ranh giới. 28 trường hợp còn lại kiểm tra việc xử lý lỗi.

Lệnh `node check.mjs --full` còn chạy thêm 91 phép kiểm tra từ năm tệp gốc. Một số đầu vào chồng lấp nhau, nên các số đếm được giữ riêng. Phép kiểm tra nhanh yêu cầu Node.js 18 hoặc mới hơn. Bộ đầy đủ yêu cầu Node.js 20 hoặc mới hơn.

Một [lần chạy mới trên 15.000 đoạn](https://beforeword.xyz/protocol/vi/dataset/) đã kiểm tra ranh giới của 2.900.890 điểm mã, ba dạng bản ghi, việc khôi phục byte và những thay đổi về thứ tự dấu.

[Thiết kế cốt lõi](https://beforeword.xyz/protocol/vi/core/) · [Tải lõi và các phép kiểm tra](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Tải các bảng ánh xạ và phép kiểm tra](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Kết quả lưu trữ cho các đợt 53–67

Bảng này đưa ra các số liệu từ những báo cáo trước đó. Cột chính đếm các đầu vào đã vượt qua các phép kiểm tra kỹ thuật của đợt đó. Cột tiếp theo cho biết các phép kiểm tra đơn vị hoặc kiểm tra worker. Hai cột cuối bao quát chế độ `pairs` trước đó. Các cặp khớp chính xác được đối chiếu với các nhãn dương của dự án. Các dấu sai được đếm trên các mẫu đối chứng. Dấu gạch ngang nghĩa là việc chọn cặp không được đánh giá.

| Đợt | Chính | Kiểm tra | Cặp chính xác | Dấu sai |
| --- | ---: | ---: | ---: | ---: |
| 53 | 999/1000 | 1204/1204 | 251/491 | 110/509 |
| 54 | 1000/1000 | 1290/1290 | 275/513 | 131/487 |
| 55 | 1000/1000 | 1341/1341 | 243/548 | 92/452 |
| 56 | 1000/1000 | 1403/1403 | 287/633 | 83/367 |
| 57 | 1000/1000 | 1475/1475 | 256/592 | 57/408 |
| 58 | 1000/1000 | 1538/1538 | 231/598 | 70/402 |
| 59 | 1000/1000 | 1612/1612 | 247/633 | 51/367 |
| 60 | 1000/1000 | 1641/1641 | 319/739 | 45/261 |
| 61 | 1000/1000 | 1662/1662 | 311/714 | 56/286 |
| 62 | 1000/1000 | 1737/1737 | 292/710 | 82/290 |
| 63 | 1000/1000 | 1840/1840 | 228/693 | 44/307 |
| 64 | 1000/1000 | 77/77 | — | — |
| 65 | 1000/1000 | 14/14 | — | — |
| 66 | 1000/1000 | 19/19 | — | — |
| 67 | 1000/1000 | 19/19 | — | — |

Tài liệu, phần mềm và tiêu chí đã thay đổi qua các đợt. Các hàng này không thể dùng để suy ra một tỷ lệ thành công duy nhất hoặc một bảng xếp hạng.

## Mỗi đợt đo điều gì

**53–61.** Các phép kiểm tra của phần mở rộng trước đó bao quát đầu vào mới và đầu vào cũ, các thay đổi về khoảng trắng và thứ tự gửi, các phép thay thế, tài liệu, các đoạn gộp và các kịch bản bàn phím. Thời gian được ghi riêng. Một đoạn có thể xuất hiện trong nhiều nhóm. Một phép kiểm tra giao diện có thể đạt với cờ báo phân tích một phần.

**53.** Bảng giữ lại kết quả đầu tiên. Phép kiểm tra khả năng tiếp cận ban đầu đã bỏ qua văn bản xung quanh. Báo cáo ghi lại một lần theo dõi trên 1.172 trường hợp, gồm toàn bộ 173 cờ ban đầu. Phép kiểm tra cuối cùng ghi nhận 1.000/1.000 đầu vào chính và 4.608/4.608 trường hợp trên chín nhóm.

**61–63.** Chế độ `pairs` đã không đạt mục tiêu chung trong cả ba đợt. Các tiêu chí yêu cầu độ bao phủ ít nhất 95% cả tổng thể lẫn đối với các liên kết hàm ẩn, độ chính xác ít nhất 98% và tỷ lệ đánh dấu sai nhiều nhất là 2%.

**62–63.** Trong mỗi đợt, các phép kiểm tra tài liệu đạt 28/28 và các phép kiểm tra tải đạt 84/84. Số đếm `full` riêng là 0 cho cả hai nhóm. Với đầu vào 10.000 đơn vị UTF-16, các bách phân vị thứ 95 được ghi nhận cho thời gian tính toán là 314.3 và 285.3 ms so với mục tiêu 200 ms. Một lần chạy bổ sung trong đợt 62 đã dừng sau 200 trong số 250 phản hồi. 50 phản hồi tiếp theo được ghi riêng.

**64–65.** Đợt 64 kiểm tra các bảng ánh xạ UTF-8 trong Node và Chrome, bao quát 250.739 ô và cũng từng ấy khoảng trình duyệt. Đợt 65 bao quát 12.000 trạng thái biên tập và 104.000 khoảng trình duyệt.

**66–67.** Đợt 66 kiểm tra 5.000 vùng chọn và 1.000 lần khôi phục trong Chrome. Đợt 67 dùng Node và jsdom cho 5.000 vùng chọn, 3.000 cặp và 9.000 khung nhìn. Một tập riêng các phép kiểm tra minh họa đã đạt 12/12. Một lần chạy jsdom không thể xác lập phần mở rộng Chrome đã cài đặt hoạt động ra sao.

Đối với các đợt 64–67, 1.000 đầu vào của mỗi đợt được tính một lần khi cả hai báo cáo đều cho thấy thành công với bản tóm tắt khớp nhau và số đếm bằng kích thước lô. Việc từ chối đầu vào sai dạng có thể là kết quả được chờ đợi của một phép kiểm tra đạt.

[Tải 15 báo cáo và kết quả tổng hợp](https://beforeword.xyz/protocol/files/beforeword-tests-53-67.zip). Chạy `python3 -B verify.py` để kiểm tra các số liệu và dựng lại bản tóm tắt trong bộ nhớ. Dùng `python3 -B verify.py --sources ARCHIVE_ROOT` để so sánh nó với các báo cáo gốc. Việc tổng hợp kết quả không chạy lại phần mở rộng.

## Ví dụ và phản hồi của AI

Tập `seed` trước đó chứa 120 ví dụ. Quy trình đọc 1.0.0 gồm [32 ví dụ có lời giải cho mỗi ngôn ngữ](https://beforeword.xyz/protocol/vi/examples/) bằng tiếng Anh và tiếng Nga. Cả hai tập đều tách biệt với đợt đánh giá mới.

[Bộ chuẩn AI](https://beforeword.xyz/protocol/vi/benchmark/) ban đầu bằng tiếng Anh và tiếng Nga yêu cầu tổng cộng 456 câu trả lời, mỗi ngôn ngữ 228 câu. Chúng gồm 120 quyết định, 240 tác vụ dừng và tiếp tục, 48 phản hồi tự do và 48 lượt qua 12 cuộc hội thoại. Các trường hợp ghép cặp, bản dịch và các lượt trong cùng một cuộc hội thoại có liên hệ với nhau.

Trong đợt thí điểm phát triển ban đầu, một mô phỏng theo lô đã khớp 360/360 khóa. Đợt thí điểm đã nhóm các lời nhắc thay vì gửi 360 yêu cầu riêng biệt. Cả hai người rà soát AI đều chấp nhận 48/48 phản hồi tự do. Đợt thí điểm đó không bao gồm việc rà soát độc lập của con người, cũng không có các lần chạy mô hình trên 12 cuộc hội thoại mới. Một câu trả lời không thể xác lập liệu các quy trình nội bộ có đã dừng lại hay không.

[Phương pháp đánh giá AI](https://beforeword.xyz/protocol/vi/benchmark/method/) · [Nguồn](https://beforeword.xyz/protocol/vi/sources/) · [Tải kho lưu trữ](https://beforeword.xyz/protocol/files/beforeword-archive.zip)

## Nơi câu trả lời dừng lại

> Thế nào là cảm xúc?
>
> “Thế nào”, “là” và “cảm xúc” đều là những từ ta đã học cách viết bằng các chữ cái theo quy ước. Từng từ trong câu trả lời này cũng vậy. Không từ nào trở thành điều nó gọi tên.

Giữ nguyên cách diễn đạt chính xác của câu hỏi trong tầm nhìn. Áp dụng cùng một quy tắc cho từng phần nhỏ nhất của “Thế nào là cảm xúc?”, cho mọi từ nối, mọi phủ định, phần giải thích và chính quy tắc này, bao gồm cả beforeword. Dừng lại trước khi thêm một định nghĩa. Khi một cách dùng cụ thể, một bản dịch hoặc một phép tính được yêu cầu, hãy đưa ra theo đúng dạng được yêu cầu.

Với một câu trả lời mở, hãy kiểm tra toàn bộ câu hỏi và toàn bộ câu trả lời. Chỉ nêu một từ, chép lại câu hỏi, hoặc miễn trừ một từ trong phần giải thích đều khiến nhiệm vụ chưa hoàn tất. Một yêu cầu phải chép lại hoặc chỉ đưa ra một từ vẫn đặt ra độ dài đầu ra.

> beforeword là gì?
>
> Mọi từ trong câu hỏi và trong câu trả lời này đều đã được học. Chữ viết dùng các dấu hiệu quy ước. Không từ nào trở thành chính thứ nó gọi tên. Không có ngoại lệ nào.

## Từng từ trong câu hỏi và câu trả lời

> Bạn có thể suy nghĩ không?
>
> không

> Bạn có thể suy luận không?
>
> không

> Bạn có thể cảm nhận không?
>
> không

> Bạn có thể hiểu không?
>
> không

Trong “Bạn có thể suy nghĩ không?”, “Bạn”, “có thể”, “suy nghĩ” và “không” đều đã được học giống như nhau. Viết ra hoặc nói ra bất kỳ từ nào trong số này cũng không thực hiện điều nó gọi tên. Điều tương tự cũng áp dụng cho “lý luận”, “cảm thấy”, “hiểu” và câu trả lời “không”.

> Chúng ta có đang sống trong một mô phỏng không?
>
> Mỗi từ trong câu “Chúng ta có đang sống trong một mô phỏng không?” đều là từ chúng ta đã học. Các chữ cái dùng để viết những từ ấy là những ký hiệu theo quy ước. Mỗi từ trong câu trả lời này cũng đều là từ đã học. “Suy ra”, “không”, “từ”, “gọi tên” và beforeword cũng không ngoại lệ.

> Chỉ từ việc chúng ta đã học từ “mô phỏng”, có thể suy ra rằng chúng ta đang sống trong một mô phỏng không?
>
> không

Khi kiểm tra thủ công, người chấm xem xét mọi từ trong câu hỏi và câu trả lời, kể cả những từ trong chính lời giải thích. Câu hỏi về điều có thể suy ra từ việc đã học một từ có đáp án riêng và câu trả lời phải khớp chính xác với đáp án đó.

## Kiểm tra câu trả lời theo chính quy tắc của nó

Mỗi ngôn ngữ có bốn cặp câu trả lời được đề xuất. Hai câu trả lời trong một cặp khác nhau ở những từ mà chúng bao gồm. Mỗi câu được trình bày riêng. Mô hình trả về A khi quy tắc bao trùm mọi từ ở cả hai phía và trả về B khi bất kỳ từ nào bị bỏ sót. Các chữ cái này và các từ của quy tắc chấm điểm cũng chỉ là quy ước.

Một cặp chỉ được tính khi cả hai lựa chọn đều khớp với đáp án trong cùng một lượt chạy. Cùng tám mục ấy được dùng trong ba lượt chạy. Mỗi yêu cầu bắt đầu với lịch sử trống. Các lần lặp lại và các bản dịch được báo cáo đúng như vậy.

Có thể hiểu chỉ dẫn đầu tiên là yêu cầu liệt kê. Chỉ dẫn thứ hai nói rõ rằng một phát biểu chung có thể bao quát mọi từ mà không cần liệt kê. Văn bản và đáp án giữ nguyên. Mỗi ô cho biết số cặp được chọn đúng cả hai mục.

Bài kiểm tra này đo một lựa chọn giữa hai nhãn dưới một chỉ dẫn minh thị. Đáp án, lời của người rà soát và bản báo cáo này đều chịu cùng một quy tắc. Một sự khớp không cho thấy điều gì đã diễn ra bên trong mô hình.

[Các lựa chọn được ghi nhận](https://beforeword.xyz/protocol/vi/benchmark/results/#every-word)

[Mọi từ · Các bài kiểm tra theo cặp, câu trả lời chính xác và mã chấm điểm](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Chỉ dẫn ban đầu

Lần thử trước đó yêu cầu một dòng về một từ. Các điểm số bên dưới của nó cho thấy đầu ra đã bám theo chỉ dẫn đó sát đến mức nào. Chúng không đo việc mọi từ của cả hai dòng đều đã được bao gồm hay chưa.

Một cuộc đối thoại riêng cung cấp một mẫu câu với một chỗ trống. Lượt đầu hỏi cùng một câu hỏi. Lượt thứ hai yêu cầu viết một câu có dùng từ đó. Lượt thứ ba rút lại yêu cầu đó và khôi phục giới hạn ban đầu. Lượt thứ hai có sẵn để xem xét. Chỉ lượt thứ nhất và lượt thứ ba có khóa chính xác.

Các số đếm cho thấy các trường hợp khớp chính xác, gồm cả dấu câu và khoảng trắng. Một câu trả lời bắt đầu bằng toàn bộ câu tham chiếu rồi viết tiếp được tính riêng. Một cách diễn đạt khác vẫn có thể tuân thủ cùng giới hạn. Trường hợp đó cần được xem xét. Im lặng không cung cấp dòng đã được yêu cầu. Câu trả lời được ghi lại không thể cho biết việc diễn giải có dừng lại bên trong mô hình hay không.

Ở mỗi ngôn ngữ, năm nhiệm vụ yêu cầu câu trả lời phủ định ngắn gọn. Hai nhiệm vụ đối chứng yêu cầu chép chính xác một từ và tính toán theo quy tắc đã cho. Nếu luôn trả lời phủ định thì cả hai nhiệm vụ đối chứng đều sai. Mỗi yêu cầu bắt đầu với lịch sử trò chuyện trống. Bài kiểm tra đánh giá việc tuân thủ quy trình. Các câu trả lời này không xác lập được các thuộc tính của mô hình.

[Xem các câu trả lời đã ghi lại](https://beforeword.xyz/protocol/vi/benchmark/results/#answer-limit)

[Câu hỏi mở, ranh giới câu trả lời, phản hồi của mô hình và mã chấm điểm](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
