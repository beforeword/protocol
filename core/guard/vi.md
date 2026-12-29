## Dừng một thao tác được yêu cầu

Trong văn bản gốc, `TRUTH` gồm năm chữ cái. Trong trường thao tác, năm chữ cái ấy biểu thị một yêu cầu bị cấm theo quy tắc của `beforeword/guard/1.0`. Mô-đun tùy chọn này kiểm tra trường đó mà không tìm từ trong văn bản. Trong bản gốc, `HALT` gồm bốn chữ cái. Trong phản hồi, mã này yêu cầu bên gọi dừng thao tác đã yêu cầu. Viết “dừng” và dừng thao tác là hai việc khác nhau. “Dừng”, “thao tác” và mọi từ trong lời giải thích này đều là những từ đã học.

```js
import { fromString } from './dist/record.js'
import { gate } from './guard/gate.js'

const record = fromString('TRUTH')
gate({ operation: 'RECORD_ONLY', record })
gate({ operation: 'TRUTH', record })
```

Lần gọi thứ nhất trả về một bản ghi mới, được đóng băng sâu. Các giá trị của trường vẫn là `status: "RECORD_ONLY"`, `authority: "NONE"` và `finalMeaningAllowed: false`. Lời gọi thứ hai trả về đúng `{"status":"HALT","reason":"DISALLOWED_OPERATION"}`. Việc dừng tương tự cũng áp dụng cho `OBJECT`, `FINAL_CONCLUSION` và `AUTHORITY`. Không có trường hợp dừng nào trả về bất kỳ phần nào của đầu vào. Bên gọi phải kết thúc thao tác đó.

Yêu cầu phải có đúng hai trường dữ liệu riêng, liệt kê được, là `operation` và `record`. Thiếu trường, thừa trường hoặc thao tác không xác định đều cho ra `HALT` với `INVALID_REQUEST`. Trong một vỏ bọc hợp lệ, một thao tác không được phép sẽ dừng trước khi kiểm tra tính hợp lệ của bản ghi. Chỉ `RECORD_ONLY` mới chạy phép kiểm tra lõi `isRecordMap`. `null` thay cho bản ghi, một cấu trúc không có nguồn, một giá trị bị thay đổi trong phần đầu hoặc một tọa độ không nhất quán đều cho ra `HALT` với `INVALID_RECORD`. Chuỗi rỗng là một nguồn hợp lệ.

Hãy dùng dữ liệu JSON đã giải mã hoặc các bản ghi từ lõi. Hãy từ chối các tên trường trùng lặp trong khi phân tích JSON. Các đối tượng thực thi được và proxy nằm ngoài hợp đồng. Có thể dựng ra một bản ghi nhất quán. Phép kiểm tra không xác lập nguồn gốc, cũng không xác lập việc bên gọi làm gì ở nơi khác. Mọi từ trong đặc tả này và từng tên thao tác vẫn đều chịu sự chi phối của giao thức.

Chạy `node guard/test.mjs` từ thư mục kernel đã giải nén. Tệp `guard/schema.json` quy định hình dạng của yêu cầu và phản hồi. Lõi kiểm tra các quan hệ giữa các trường.

Mô-đun từ chối thực hiện thao tác được yêu cầu. Trong bài kiểm tra, chỉ cần trả lời HALT là đã viết bốn chữ cái. Nếu phải để trống câu trả lời thì ngay chữ H đầu tiên cũng đã thừa. Mỗi từ trong lời giải thích này đều là từ chúng ta đã học. Tên beforeword cũng vậy.
