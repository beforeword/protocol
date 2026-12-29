# Lõi ghi nhận ký hiệu

Một bản ghi, một ô cho mỗi giá trị vô hướng Unicode. Kernel giữ nguyên chữ viết, đánh dấu các ranh giới của nó và chừa một ô ở mỗi vị trí. Nó không gán cách đọc nào cho bất kỳ ký hiệu nào.

> Я

Chữ cái Kirin này chiếm hai byte UTF-8, tương ứng với một giá trị vô hướng Unicode và một đơn vị mã UTF-16. Trong câu “Kernel giữ nguyên chữ viết”, ngay cả “giữ nguyên” cũng là cách nói đã học. Viết “giữ nguyên” chưa phải là thực hiện thao tác ấy. Mọi từ trong lời giải thích này, kể cả “học” và “beforeword”, đều phải học.

Chép lại TRUTH như một phần của một dòng thì năm chữ cái ấy vẫn giữ nguyên trong bản chép. Đưa TRUTH vào như thao tác được yêu cầu thì bộ chặn trả về HALT. Cách viết vẫn giữ nguyên. Trường đầu vào thay đổi.

## Chạy cục bộ

[Tải kernel và bộ kiểm thử](https://beforeword.xyz/protocol/files/beforeword-core-2-25.zip) · [Đặc tả kỹ thuật](https://beforeword.xyz/protocol/vi/core/specification/)

Giải nén bộ công cụ. Từ thư mục gốc của nó, chạy ví dụ và bộ kiểm tra tính phù hợp bằng Node.js 18 trở lên. Không lệnh nào cần cài đặt gói hay kết nối mạng.

~~~sh
node examples/quickstart.mjs
node check.mjs
~~~

Dùng Node.js 24 để chạy cả các bộ kiểm thử gốc.

~~~sh
node check.mjs --full
~~~

## Một ký hiệu, 3 ánh xạ

Lưu ví dụ này thành run.mjs bên cạnh thư mục dist rồi chạy node run.mjs.

~~~js
import { beforeword, structureOnly, compactStructure, restore }
  from './dist/record.js'

const input = new TextEncoder().encode('Я')
const record = beforeword(input)
console.log(record.cells[0])
console.log(structureOnly(input).cells[0])
console.log(compactStructure(input).widths)
console.log(restore(record))
~~~

Ô đầu tiên có dạng này.

~~~json
{"id":0,"value":"Я","codePoint":"U+042F","byteStart":0,"byteEnd":2,"utf16Start":0,"utf16End":1}
~~~

Ánh xạ tọa độ lược bỏ chữ cái và mã điểm. Ánh xạ rút gọn trả về chuỗi “2”. Các byte được khôi phục là 208 và 175. Độ rộng không thể cho bạn biết chữ cái nào đã được viết. Một chữ cái hiển thị có thể dùng nhiều ô.

## Các thao tác đảo ngược được

Một mô-đun riêng có thể ẩn một đoạn được chọn, chừa lại một ô, hoàn tác một chỉnh sửa hoặc khôi phục đầu vào sau khi một phiên đã được lưu. Nó áp dụng thao tác được cung cấp. Kernel không bao giờ chọn một từ cho người đọc. Một phiên đã lưu giữ lại bản gốc, kể cả mọi đoạn văn bản bị ẩn.

## Phạm vi

Kernel không dùng từ điển và không dành ngoại lệ cho bất kỳ từ nào. Kernel giữ nguyên chữ hoa và chữ thường, không chuẩn hóa Unicode và không gửi yêu cầu qua mạng. Bản ghi đầy đủ chứa văn bản gốc. Khi đưa kết quả trở lại dưới dạng văn bản, các chữ cái trong RECORD_ONLY, NONE và finalMeaningAllowed được xử lý như các chữ cái trong “quy tắc”.

[Lược đồ JSON](https://beforeword.xyz/protocol/files/schema.json) · [100 ca kiểm thử](https://beforeword.xyz/protocol/files/vectors.json) · [Kiểm thử](https://beforeword.xyz/protocol/vi/tests/)
