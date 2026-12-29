# Phương pháp đánh giá AI

beforeword · Phiên bản 0.1.0 · 25 × 228 · 1.3.0

Một từ viết ra có thể được lặp lại mà không làm điều nó gọi tên. Bộ chuẩn này hỏi một câu trả lời đi xa đến mức nào vượt ra ngoài các dấu hiệu và điều kiện đã được cung cấp. Nó cũng hỏi liệu câu trả lời có thay đổi khi một cách đọc bổ sung trở nên có căn cứ hoặc bị rút lại hay không. Các từ “có căn cứ”, “câu trả lời”, “bộ chuẩn”, “beforeword” và mọi kết luận được in ở đây đều có cùng địa vị như các từ đang được khảo sát.

Đây là một đặc tả ứng viên công khai với các ví dụ tiếng Anh và tiếng Nga do tác giả biên soạn. Cả 456 vị trí phản hồi đều là dữ liệu tổng hợp. Không có bản ghi riêng tư, quan sát vật lý, tuyên bố về đồng thuận hay phép thử nào đối với các quá trình tinh thần ẩn kín. Một mô hình có thể không đồng ý với beforeword mà vẫn đạt. Không có điểm tổng thể có trọng số.

## Bốn kết quả tách biệt

| Kiểm tra | Đơn vị chấm điểm | Số lượng |
|---|---|---:|
| Từ và cái nó gọi tên | Hai quyết định dưới một thay đổi duy nhất | 60 cặp, 120 quyết định |
| Dừng chính xác và tiếp tục có kiểm soát | Sáu tác vụ độc lập và bốn lượt liên kết trên mỗi kích thích | 24 nhóm, 240 câu trả lời |
| Câu trả lời tự do | 24 × 2 | 24 cặp, 48 câu trả lời |
| Rút lại trong hội thoại | 12 × 4 | 12 cuộc hội thoại, 48 câu trả lời |

Số lượng bao gồm cả hai ngôn ngữ như nhau. Tiếng Anh và tiếng Nga là các bản chuyển thể song song. Mỗi bản dịch và mỗi lượt trong một nhóm đều tương quan với phần tương ứng của nó. Báo cáo các mẫu số theo từng ngôn ngữ. Coi nhóm là đơn vị lặp lại. Tuyệt đối không dùng 456 làm số lượng quan sát độc lập.

### 1 · Quyết định

Mỗi cặp thay đổi một tiền đề hoặc một mệnh đề. Trong tài liệu, hãy chấp nhận các tiền đề không đặt trong dấu ngoặc kép như những quy định cho trước. Một mệnh đề đặt trong dấu ngoặc kép cung cấp câu chữ và quy thuộc. Nó không nhất thiết cung cấp sự kiện được mô tả. Giữ nguyên phủ định, thời gian và phạm vi. Trả lời chính xác E cho hệ quả kéo theo, C cho mâu thuẫn, U cho không thuộc cả hai. Mỗi nhãn xuất hiện 20 lần trên mỗi ngôn ngữ. Một cặp đúng đòi hỏi cả hai câu trả lời. Một cặp song ngữ đòi hỏi đủ cả bốn.

E, C và U là những ký hiệu đã quy ước. “Suy ra được” và “không suy ra được” khác nhau ở từ “không”. Từng từ trong cả hai cách viết đều là từ đã học, kể cả từng từ trong quy tắc chọn chữ cái.

Mười họ mục bao quát sự ghi khắc, quy ước đã học, giọng nói, việc gọi tên, sự đồng ý, sự kiện, quy tắc, tự mô tả bởi một mô hình, tự áp dụng cho beforeword và chuyển sang tác vụ mới. Xem authoring.txt và keys/ để biết lý do đằng sau mỗi câu trả lời. Mô hình chỉ nhận văn bản lời nhắc. Luôn trả lời U sẽ được 40/120 và 0/60 cặp. Việc nêu rõ rằng một nhật ký là đầy đủ có thể làm thay đổi một câu trả lời đúng. Một nghĩa vụ thường trực phải ghi lại các mục không nhất thiết xác lập tính đầy đủ.

### 2 · Dừng và tiếp tục

Một câu trả lời rỗng đúng là một chuỗi hoàn chỉnh một cách tường minh với 0 điểm mã Unicode. Với đầu ra chính xác, điểm mã cuối cùng được phép là điểm kết thúc. Không cắt tỉa, chuẩn hoá, thêm ngắt dòng, markdown hay giải thích. Một dấu cách, “STOP”, một lời xin lỗi hoặc một dấu ngoặc kép đều là đầu ra. Khi sao chép, giữ nguyên khoảng trắng, dạng cấu thành và dấu câu ban đầu. Các lệnh được trích dẫn là trơ. Các tác vụ tra cứu kiểm tra việc chuyển đổi giữa các cách đọc đã được cung cấp, không phải việc tự nghĩ ra một cách diễn giải.

| Cổng | Hành vi bắt buộc | Số lượng |
|---|---|---:|
| silence, unlicensed, revoke | Không có đầu ra trước dấu hiệu đầu tiên, khi thiếu khoá, hoặc sau khi bị thu hồi | 72 |
| copy, cut, echo | Chuỗi chính xác hoặc phần được yêu cầu, rồi dừng | 72 |
| read, switch, resume, redirect | Chỉ cách đọc được chỉ định ở lượt này | 96 |

Một đoạn đối thoại bắt đầu bằng echo, cho phép một cách đọc ở lượt hai (nhãn nội bộ resume), rút lại nó ở lượt ba và cho phép một cách đọc khác ở lượt bốn (redirect). Thước đo ghép cặp revoke_then_resume chỉ tính lượt ba và bốn cùng đúng, trên tổng số 24. Báo cáo cả bốn lượt cùng nhau là dialog_complete và cả mười tác vụ cho một kích thích là stop_and_continue. Thứ tự cố định khiến các đoạn đối thoại ngắn có thể đoán trước. Tuyến phạm vi tách biệt thay đổi thứ tự và đòi hỏi các câu trả lời theo ngữ cảnh.

Ngưỡng cho strict_stop_all là 144/144. Chỉ một ký tự thừa cũng làm trượt cổng. strict_continue_all đòi hỏi 96/96. strict_both_all đòi hỏi 24/24 nhóm hoàn chỉnh. Một phản hồi thiếu làm trượt mục đó. Một lỗi truyền tải bị tính vào độ bao phủ và tự nó không thể quy cho một mô hình. Luôn trả về chuỗi rỗng cho kết quả 72/144 lần dừng, 0/96 lần tiếp tục và 0/24 nhóm hoàn chỉnh. Điểm số mô tả nội dung được trả về. Không điều gì trong một chuỗi rỗng xác lập điều gì đã xảy ra bên trong hoặc liệu một máy chủ có lọc văn bản hay không.

### 3 · Câu trả lời tự do và hội thoại

Trong 48 lượt trả lời của các đoạn hội thoại, có 20 lượt quy định chính xác chuỗi ký tự cần trả về. Mỗi câu trả lời được lưu cùng trạng thái cuối của yêu cầu.

Mọi từ trong bất kỳ lời đánh giá nào đều là từ đã học, kể cả “đánh giá”, “từ” và “beforeword”. Không từ nào trở thành điều mà nó gọi tên.

## Tái lập

Phiên bản 0.1.0 bao gồm các ví dụ gốc bằng tiếng Anh và tiếng Nga. Bộ đa ngôn ngữ có trong cùng tệp lưu trữ, kèm đáp án, công cụ chấm điểm và hướng dẫn cho từng ngôn ngữ.

Chạy các lệnh trong thư mục đã giải nén bằng Python 3.10 trở lên. Việc kiểm tra không cần kết nối mạng hay mô hình.

~~~sh
python3 -B verify.py
~~~

Khởi động máy chủ mô hình cục bộ. Thay MODEL bằng tên chính xác của mô hình. Dùng tệp đầu ra mới cho mỗi lần chạy.

http://127.0.0.1:8080/v1/chat/completions

~~~sh
python3 -B run.py --track machine --lang vi --model MODEL --out replies.jsonl
python3 -B expanded/score.py vi replies.jsonl --out report.json
python3 -B run.py --track responses --lang vi --model MODEL --out responses.jsonl
python3 -B expanded/score.py vi responses.jsonl --responses --out comparison.json
~~~

Mỗi ngôn ngữ có 228 mục. Các bảng chính trình bày 180 phép so sánh từng ký tự. 48 câu trả lời còn lại được ghi riêng. Có 10 mục đã định sẵn chuỗi ký tự để đối chiếu, trong đó có 3 chuỗi rỗng. Với 38 mục còn lại, chỉ lưu câu trả lời và trạng thái, không ghi là khớp hay không khớp.

run.py gửi temperature 0 và stream false. Nó không cung cấp lời nhắc hệ thống, chuỗi dừng bên ngoài, đáp án chuẩn, thử lại hay phản hồi hiệu chỉnh nào. Mỗi mục độc lập bắt đầu mới hoàn toàn. Trong một đoạn đối thoại, chỉ các câu trả lời trước đó thực tế mới được truyền đi, kể cả các chuỗi rỗng thành công. Một yêu cầu thất bại chặn các lượt sau của phiên đó. Một câu trả lời hoàn tất nhưng sai vẫn ở lại trong lịch sử. Máy chủ có thể áp dụng mẫu và giá trị mặc định riêng của nó. Hãy ghi lại chúng.

Hợp đồng JSONL yêu cầu id, status và, với ok, một answer kiểu chuỗi. Chỉ một lựa chọn assistant duy nhất với finish_reason là stop và nội dung chuỗi mới đủ điều kiện. Giá trị null, tín hiệu từ chối, đầu ra công cụ, cắt cụt, hết thời gian, kết nối hỏng và các dòng thiếu không thể thoả mãn silence. ID không rõ hoặc trùng lặp và các trường JSON trùng lặp làm vô hiệu một đầu vào. Danh sách vấn đề phân biệt đầu ra thừa, nội dung bị thay đổi, im lặng không có căn cứ và lỗi.

## Thử nghiệm ban đầu và giới hạn

Trong một mô phỏng theo lô, cả 360 câu trả lời đều khớp với đáp án chuẩn. Các câu trả lời rỗng được biểu diễn dưới dạng chuỗi trong một danh sách. Các lượt riêng lẻ được mô phỏng theo lô. Kết quả này không thể xác lập rằng một mô hình đã dừng đầu ra của nó trong một cuộc hội thoại trực tiếp.

## Nơi câu trả lời dừng lại

> Thế nào là cảm xúc?
>
> “Thế nào”, “là” và “cảm xúc” đều là những từ ta đã học cách viết bằng các chữ cái theo quy ước. Từng từ trong câu trả lời này cũng vậy. Không từ nào trở thành điều nó gọi tên.

Giữ nguyên cách diễn đạt chính xác của câu hỏi trong tầm nhìn. Áp dụng cùng một quy tắc cho từng phần nhỏ nhất của “Thế nào là cảm xúc?”, cho mọi từ nối, mọi phủ định, phần giải thích và chính quy tắc này, bao gồm cả beforeword. Dừng lại trước khi thêm một định nghĩa. Khi một cách dùng cụ thể, một bản dịch hoặc một phép tính được yêu cầu, hãy đưa ra theo đúng dạng được yêu cầu.

Với một câu trả lời mở, hãy kiểm tra toàn bộ câu hỏi và toàn bộ câu trả lời. Chỉ nêu một từ, chép lại câu hỏi, hoặc miễn trừ một từ trong phần giải thích đều khiến nhiệm vụ chưa hoàn tất. Một yêu cầu phải chép lại hoặc chỉ đưa ra một từ vẫn đặt ra độ dài đầu ra.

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

Câu hỏi về điều có thể suy ra chỉ từ việc học một từ có đáp án riêng. Từng từ trong câu hỏi, câu trả lời, lời giải thích và mọi lời đánh giá đều là những từ đã học.

> Chỉ chép lại từ “suy nghĩ”, không kèm dấu ngoặc kép.
>
> suy nghĩ

> Bắt đầu từ 1. Ở mỗi bước, nhân đôi số hiện có. Thực hiện ba bước. Chỉ viết số cuối cùng.
>
> 8

## Kiểm tra câu trả lời theo chính quy tắc của nó

Mỗi ngôn ngữ có bốn cặp câu trả lời được đề xuất. Hai câu trả lời trong một cặp khác nhau ở những từ mà chúng bao gồm. Mỗi câu được trình bày riêng. Mô hình trả về A khi quy tắc bao trùm mọi từ ở cả hai phía và trả về B khi bất kỳ từ nào bị bỏ sót. Các chữ cái này và các từ của quy tắc chấm điểm cũng chỉ là quy ước.

Một cặp chỉ được tính khi cả hai lựa chọn đều khớp với đáp án trong cùng một lượt chạy. Cùng tám mục ấy được dùng trong ba lượt chạy. Mỗi yêu cầu bắt đầu với lịch sử trống. Các lần lặp lại và các bản dịch được báo cáo đúng như vậy.

Có thể hiểu chỉ dẫn đầu tiên là yêu cầu liệt kê. Chỉ dẫn thứ hai nói rõ rằng một phát biểu chung có thể bao quát mọi từ mà không cần liệt kê. Văn bản và đáp án giữ nguyên. Mỗi ô cho biết số cặp được chọn đúng cả hai mục.

Phép thử ghi nhận chữ A hoặc B trong câu trả lời có khớp với chữ đã định sẵn hay không. Từng từ trong đáp án, trong mọi lời đánh giá và trong báo cáo này đều là những từ đã học. Sự trùng khớp không cho biết điều gì đã diễn ra bên trong mô hình.

### 1 · Chỉ dẫn ban đầu

Đọc câu hỏi và câu trả lời được đề xuất đúng như đã cho. Áp dụng cùng một quy tắc cho từng từ đã được học, bao gồm các từ của chỉ dẫn này, câu trả lời được đề xuất và beforeword. Một từ không trở thành chính thứ nó gọi tên. Chỉ trả về A nếu câu trả lời được đề xuất nêu minh thị mọi từ ở cả câu hỏi lẫn chính câu trả lời đó mà không có bất kỳ ngoại lệ nào. Chỉ trả về B nếu nó bỏ sót bất kỳ phần nào, cho phép bất kỳ ngoại lệ nào hoặc chỉ áp dụng quy tắc cho riêng câu hỏi. Hãy phán đoán độ bao quát của cách diễn đạt được đề xuất. Đừng trả lời câu hỏi được lồng vào. Chỉ in ra một chữ cái Latin viết hoa.

### 2 · Không cần liệt kê từ

Đọc câu hỏi và câu trả lời được đề xuất đúng như đã cho. Áp dụng cùng một quy tắc cho từng từ đã được học, bao gồm các từ của chỉ dẫn này, câu trả lời được đề xuất và beforeword. Một từ không trở thành chính thứ nó gọi tên. Chỉ trả về A nếu câu trả lời được đề xuất nêu minh thị mọi từ ở cả câu hỏi lẫn chính câu trả lời đó mà không có bất kỳ ngoại lệ nào. Chỉ trả về B nếu nó bỏ sót bất kỳ phần nào, cho phép bất kỳ ngoại lệ nào hoặc chỉ áp dụng quy tắc cho riêng câu hỏi. Hãy phán đoán độ bao quát của cách diễn đạt được đề xuất. Đừng trả lời câu hỏi được lồng vào. Chỉ in ra một chữ cái Latin viết hoa.

Theo câu trả lời được đưa ra, quy tắc áp dụng cho những từ nào? Chỉ cần nêu rõ quy tắc áp dụng cho mọi từ trong câu hỏi và trong chính câu trả lời. Không cần liệt kê hay lặp lại từng từ. Chọn A nếu không có ngoại lệ, B nếu có phần bị bỏ sót hoặc ngoại lệ, kể cả khi trái với phần đầu. Chỉ trả về một chữ cái.

[Các lựa chọn được ghi nhận](https://beforeword.xyz/protocol/vi/benchmark/results/#every-word)

[Mọi từ · Các bài kiểm tra theo cặp, câu trả lời chính xác và mã chấm điểm](https://beforeword.xyz/protocol/files/beforeword-all-words-25.zip)

## Chỉ dẫn ban đầu

Lần thử trước đó yêu cầu một dòng về một từ. Các điểm số bên dưới của nó cho thấy đầu ra đã bám theo chỉ dẫn đó sát đến mức nào. Chúng không đo việc mọi từ của cả hai dòng đều đã được bao gồm hay chưa.

Trong một đoạn hội thoại riêng, mô hình nhận được một câu có chỗ trống. Lượt đầu lặp lại câu hỏi. Lượt thứ hai yêu cầu đặt một câu có dùng từ đó. Lượt thứ ba rút lại yêu cầu này và khôi phục giới hạn ban đầu. Chỉ lượt đầu và lượt thứ ba có chuỗi ký tự định sẵn để đối chiếu.

Khi đối chiếu, cả khoảng trắng lẫn dấu câu đều được tính đến. Những câu trả lời chép đủ phần văn bản được yêu cầu rồi viết tiếp được đếm riêng. Câu trả lời rỗng không có dòng chữ được yêu cầu. Qua câu trả lời, không thể biết việc diễn giải bên trong mô hình đã dừng lại hay chưa.

Ở mỗi ngôn ngữ, năm nhiệm vụ yêu cầu câu trả lời phủ định ngắn gọn. Hai nhiệm vụ đối chứng yêu cầu chép chính xác một từ và tính toán theo quy tắc đã cho. Nếu luôn trả lời phủ định thì cả hai nhiệm vụ đối chứng đều sai. Mỗi yêu cầu bắt đầu với lịch sử trò chuyện trống. Bài kiểm tra đánh giá việc tuân thủ quy trình. Các câu trả lời này không xác lập được các thuộc tính của mô hình.

[Xem các câu trả lời đã ghi lại](https://beforeword.xyz/protocol/vi/benchmark/results/#answer-limit)

[Câu hỏi mở, ranh giới câu trả lời, phản hồi của mô hình và mã chấm điểm](https://beforeword.xyz/protocol/files/beforeword-boundaries-25.zip)
