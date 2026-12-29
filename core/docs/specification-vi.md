# beforeword · Bản đồ bản ghi và các chỉnh sửa có thể đảo ngược

Đặc tả triển khai · ngày 29 tháng 12 năm 2026 · Ứng viên phát hành `1.0.0-rc.1`

Trong [Quy trình đọc](https://beforeword.xyz/protocol/vi/), các dòng “Kirill.” và “Kirill!” khác nhau ở 1 vị trí. Mỗi dấu câu cuối cùng chiếm 1 byte. Chỉ riêng bản đồ độ dài cho ra cùng một kết quả cho cả 2 dòng. Một bản ghi đầy đủ giữ lại khác biệt đó. Lớp chỉnh sửa có thể giữ lại dòng thứ nhất và hiển thị dòng thứ hai nếu bên gọi cung cấp thay đổi đó. Không thao tác nào trong 2 thao tác ấy cung cấp giọng nói của người đã gọi tên.

## 1. Phạm vi và phiên bản

| Mã định danh | Áp dụng cho | Điểm vào JavaScript |
| --- | --- | --- |
| `beforeword/1.0` | Bản ghi, tọa độ và tọa độ nén | `dist/record.js` · `PROTOCOL` |
| `beforeword/transform/1.0` | Phiên, biến thể được chiếu và lịch sử đã lưu | `dist/index.js` · `TRANSFORM` |

Phiên bản sản phẩm là 2.0. 2 chuỗi ở trên nhận diện các định dạng dữ liệu. Khớp từng chuỗi chính xác, kể cả chữ hoa chữ thường. Phiên bản gói tham chiếu là riêng biệt. Giữ cả 2 mô-đun ES cùng nhau. Mô-đun thứ hai nhập mô-đun thứ nhất và tái xuất API công khai của nó. Một cách triển khai chỉ riêng bản đồ bản ghi có thể dùng mô-đun thứ nhất một cách độc lập.

Hợp đồng bao quát chuỗi được cung cấp cho mô-đun. Mọi vị trí đều được xử lý như nhau, gồm cả dấu câu, từ “beforeword” và các tên trường bên dưới. Phần lõi không chọn đoạn nào, không gán cách đọc nào và không đề xuất giá trị nào cho một ô. Chỉ các chỉnh sửa tường minh mới tạo ra một biến thể. Giao thức không đòi hỏi thay đổi cũng không chọn quy tắc để đọc một dòng như `1 + 1 = 10`.

Các quy tắc sau đây quy định các kết quả có thể quan sát được. Một cách triển khai khác có thể dùng cấu trúc dữ liệu khác. Chi tiết về các giá trị JavaScript, ngoại lệ và tính đồng nhất đối tượng quy định API tham chiếu.

## 2. Đầu vào và ký pháp

### Giải mã nghiêm ngặt

Một bản ghi là một chuỗi hữu hạn các byte theo UTF-8 nghiêm ngặt. Đầu vào rỗng là hợp lệ. Các hàm byte chấp nhận một `Uint8Array` được hậu thuẫn bởi vùng nhớ không chia sẻ. Chúng chỉ sao chép phần nhìn được cung cấp. Byte 0 là byte đầu tiên của nó, kể cả với một mảng con. Việc sửa đổi đầu vào về sau không thể làm thay đổi kết quả.

Đọc từ trái sang phải theo thứ tự lưu trữ. Ở mỗi byte bắt đầu, chấp nhận đúng 1 hàng của bảng này. Các mục là hệ thập lục phân, các khoảng là bao gồm hai đầu, và dấu gạch ngang nghĩa là không có byte tiếp theo. Đây là các chuỗi trong RFC 3629 §4.

| Thứ nhất | Thứ hai | Thứ ba | Thứ tư |
| --- | --- | --- | --- |
| 00–7F | — | — | — |
| C2–DF | 80–BF | — | — |
| E0 | A0–BF | 80–BF | — |
| E1–EC hoặc EE–EF | 80–BF | 80–BF | — |
| ED | 80–9F | 80–BF | — |
| F0 | 90–BF | 80–BF | 80–BF |
| F1–F3 | 80–BF | 80–BF | 80–BF |
| F4 | 80–8F | 80–BF | 80–BF |

Với 1 byte đơn, dùng giá trị của nó. Với một chuỗi nhiều byte có độ dài 2, 3 hoặc 4, lần lượt lấy 5, 4 hoặc 3 bit thấp của byte đầu tiên. Nối 6 bit thấp của từng byte tiếp diễn theo đúng thứ tự. Nếu không hàng nào khớp, kể cả ở phần đuôi bị cắt cụt, thì thất bại tại byte bắt đầu của chuỗi đó. Không trả về kết quả từng phần.

Các bộ điều hợp chuỗi chấp nhận một chuỗi JavaScript nguyên thủy. Đọc mỗi surrogate cao `D800–DBFF` cùng đúng 1 surrogate thấp theo sau `DC00–DFFF`. Với các đơn vị mã `h` và `l`, giá trị vô hướng là `0x10000 + (h - 0xD800) * 1024 + l - 0xDC00`. Loại bỏ mọi surrogate không ghép cặp tại chính chỉ số UTF-16 của nó. Mọi đơn vị khác đứng một mình. Truyền trực tiếp một chuỗi cho bộ điều hợp khi phép kiểm tra này là quan trọng. Một phép chuyển đổi sơ bộ bằng `TextEncoder` có thể đã thay thế một surrogate không ghép cặp.

Giữ nguyên U+FEFF kể cả ở đầu, một U+FFFD theo nghĩa đen, U+0000, các ký tự điều khiển, các giá trị vô hướng chưa được gán và các noncharacter. Giữ nguyên chữ hoa chữ thường, khoảng trắng và ký tự kết thúc dòng. Không chuẩn hóa, cắt tỉa, thay thế lỗi, chuyển đổi kiểu chữ, nhận diện ngôn ngữ hoặc phân đoạn thành từ hay cụm tự dạng. CR và LF chiếm các vị trí riêng biệt. Các chuỗi `"é"` và `"e\u0301"` lần lượt có 1 và 2 ô. Các escape được đặt trong dấu ngoặc kép trong ví dụ biểu thị các giá trị chuỗi đã được giải mã.

### Ba hệ tọa độ

Một **ô** biểu diễn 1 giá trị vô hướng Unicode theo thứ tự chuỗi logic, không phụ thuộc vào dàn trang hay hướng viết. Một glyph có thể trải trên nhiều ô. Với `n` ô thì có `n + 1` biên được đánh số từ 0 đến `n`. Một khoảng `[from,to)` bao gồm đầu mút trái và loại trừ đầu mút phải của nó. Yêu cầu `0 ≤ from ≤ to ≤ n`. Khoảng rỗng `[n,n)` là hợp lệ, kể cả khi `n = 0`.

Một ô có hai ranh giới, một ở trước và một ở sau. Cách đọc `n + 1` được học theo quy ước. “Một”, “trước”, “sau” và mọi từ giải thích ký hiệu này cũng đều phải học.

Mọi chỉ số, độ dời và số đếm đều là số nguyên từ 0 đến 9.007.199.254.740.991, tùy theo giới hạn chuỗi áp dụng. Loại bỏ số 0 âm, phân số, số không hữu hạn và các phép chuyển đổi ngầm. Độ dời byte đếm các byte UTF-8. Độ dời UTF-16 đếm các đơn vị mã.

| Giá trị vô hướng, hệ thập lục phân | Độ rộng UTF-8 | Độ rộng UTF-16 |
| --- | --- | --- |
| 0000–007F | 1 | 1 |
| 0080–07FF | 2 | 1 |
| 0800–D7FF hoặc E000–FFFF | 3 | 1 |
| 10000–10FFFF | 4 | 2 |

Gọi `B(i)` và `U(i)` là số byte và số đơn vị UTF-16 trước biên `i`. Cả 2 đều bắt đầu từ 0. Với mỗi giá trị vô hướng tại chỉ số `i`, cộng các độ rộng tương ứng để thu được `B(i+1)` và `U(i+1)`. 4 độ dời của nó theo thứ tự là `B(i)`, `B(i+1)`, `U(i)`, `U(i+1)`. **Ô** của nó là đối tượng `{from: i, to: i+1}`. Ô không có trường nội dung. Mọi chỉnh sửa sẽ dùng các biên giá trị vô hướng gốc này, kể cả sau khi biến thể đã đổi độ dài.

## 3. Hợp đồng dữ liệu

### Phần đầu chung

Mỗi bản đồ, phiên, phép chiếu và lịch sử đã lưu đều bắt đầu bằng 5 trường. Các trường xuất hiện trực tiếp trong đối tượng. Không có phần đầu lồng nhau. Trường đầu tiên phụ thuộc vào lớp.

| Trường theo thứ tự đầu ra | Giá trị JSON bắt buộc |
| --- | --- |
| `protocol` | `"beforeword/1.0"` cho bản đồ hoặc `"beforeword/transform/1.0"` cho lớp chỉnh sửa |
| `status` | `"RECORD_ONLY"` |
| `authority` | `"NONE"` |
| `finalMeaningAllowed` | `false` |
| `encoding` | `"UTF-8"` |

Với mọi đầu vào, giá trị của `finalMeaningAllowed` luôn là `false`. Quy tắc này không cho phép ấn định cách đọc cuối cùng. Giá trị ấy không khẳng định văn bản gốc sai. Tên và giá trị của các trường không xác nhận tác giả, sự đồng ý hay tính đúng đắn của một nhận định. Bản ghi trong phiên giữ nguyên phần đầu của lõi. “Quy tắc”, “không” và “sai” cũng là những từ đã học.

Mỗi đối tượng được liệt kê có đúng các trường đã chỉ định. Mảng là đặc và có thứ tự. Dùng dữ liệu thông thường với các thuộc tính dữ liệu riêng có thể liệt kê được. Giữ proxy, getter và đối tượng thực thi ở ngoài API. Đối với byte tham chiếu, phát ra các khóa theo thứ tự đã cho bằng ECMAScript `JSON.stringify` không dùng replacer, không khoảng trắng thừa và không escape bổ sung. Mã hóa kết quả bằng UTF-8 không có BOM bao đầu và không có ký tự xuống dòng cuối. Điều này giữ nguyên mọi U+FEFF bên trong nguồn. Các ví dụ mở rộng dùng khoảng trắng để dễ đọc.

Trình đọc kiểm tra các giá trị đã giải mã và có thể chấp nhận thứ tự thành viên đối tượng khác. Các cách viết JSON như `"Я"` và `"\u042F"` giải mã thành cùng một giá trị. Ở nơi phải cưỡng chế khóa duy nhất, hãy kiểm tra chúng trước khi phân tích cú pháp. JavaScript `JSON.parse` giữ lại lần xuất hiện cuối cùng.

### Ba bản đồ

| Hàm dựng | Kết quả | Các trường theo sau phần đầu |
| --- | --- | --- |
| `beforeword(bytes)`, `fromString(text)` | `RecordMap` | `source`, `cells`, `slots` |
| `structureOnly(bytes)`, `expandStructure(compact)` | `StructureMap` | `cells`, `slots` |
| `compactStructure(bytes)` | `CompactMap` | `widths` |

Bản đồ đầy đủ chứa `source` đã giải mã chính xác. Mỗi mảng có độ dài `n`. Mỗi ô mang `id` tính từ 0, chuỗi đơn vô hướng `value`, nhãn `codePoint` của nó và 4 độ lệch. Ghi nhãn dưới dạng `U+` theo sau bởi các chữ số thập lục phân viết hoa, đệm 0 bên trái đến tối thiểu 4 chữ số. Việc nối mọi `value` theo thứ tự phải cho ra toàn bộ nguồn.

Đối với các byte `D0 AF`, bản đồ đầy đủ là

```json
{
  "protocol": "beforeword/1.0",
  "status": "RECORD_ONLY",
  "authority": "NONE",
  "finalMeaningAllowed": false,
  "encoding": "UTF-8",
  "source": "Я",
  "cells": [
    {
      "id": 0, "value": "Я", "codePoint": "U+042F",
      "byteStart": 0, "byteEnd": 2, "utf16Start": 0, "utf16End": 1
    }
  ],
  "slots": [{"from": 0, "to": 1}]
}
```

Bản đồ cấu trúc bỏ `source`. Các ô của nó chứa đúng `id`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End` theo đúng thứ tự đó. Tọa độ và vị trí khớp với bản đồ đầy đủ.

Bản đồ gọn lưu 1 chữ số ASCII từ `1` đến `4` cho mỗi vô hướng, theo thứ tự, dưới dạng một chuỗi `widths` duy nhất không có dấu phân cách. Mỗi chữ số cho biết độ rộng UTF-8. Dựng lại bản đồ cấu trúc bằng các tổng tiền tố trong §2. Mức tăng UTF-16 là 2 với chữ số `4` và 1 trong các trường hợp khác. Tạo 1 vị trí cho mỗi chữ số. Đầu vào rỗng cho ra `widths: ""`, hoặc 2 mảng rỗng trong một trong hai bản đồ mở rộng, với `source: ""` trong bản đồ đầy đủ.

### Kiểm định và khôi phục byte

Dùng `isRecordMap(x)`, `isStructureMap(x)` hoặc `isCompactMap(x)` trên dữ liệu đã giải mã. Mỗi hàm trả về một boolean cho đúng hình dạng đó. Kiểm định phần đầu, các khóa được phép và kiểu. Trong bản đồ gọn, kiểm tra từng chữ số. Trong các bản đồ mở rộng, xác minh cả 2 độ dài mảng, mọi chỉ số, mọi vị trí và mọi biên liên tiếp tính từ 0. Trong bản đồ cấu trúc, yêu cầu độ rộng byte từ 1 đến 4 và độ rộng UTF-16 khớp tương ứng. Trong bản đồ đầy đủ, duyệt nguồn một cách độc lập, so sánh từng vô hướng, nhãn và độ rộng, và yêu cầu ô cuối cùng phải dùng hết nguồn. Chỉ kiểm tra hình dạng thì sẽ bỏ sót các điểm không nhất quán giữa các trường.

`expandStructure` kiểm định bản đồ gọn trước. `restore(record)` kiểm định lại bản đồ đầy đủ trước khi cấp phát một `Uint8Array` mới có độ dài `B(n)`. Mã hóa giá trị của từng ô theo thứ tự bằng chuỗi UTF-8 ngắn nhất trong §2. Với một giá trị nhiều byte, đặt các nhóm 6 bit thấp liên tiếp vào các byte tiếp nối từ phải sang trái với tiền tố `10`. Gắn tiền tố cho các bit còn lại bằng `110`, `1110` hoặc `11110` cho độ rộng 2, 3 hoặc 4. Cách mã hóa duy nhất được chấp nhận của mỗi vô hướng làm cho việc khôi phục từng byte trở nên khả thi. Một đầu vào chuỗi sẽ khôi phục mã hóa UTF-8 của chuỗi đó.

Không dạng tọa độ nào có thể cung cấp các giá trị gốc trong trường hợp tổng quát. Cả hai đều bộc lộ các mẫu độ dài. Việc kiểm định kiểm tra tính nhất quán nội bộ. Hãy xác nhận tính đồng nhất với một nguồn được giữ riêng bằng cách so sánh các byte đã khôi phục với nguồn đó.

## 4. Phạm vi và tra cứu ngược

Dùng một bản đồ đầy đủ hoặc cấu trúc mới, hoặc một bản sao bất biến đã được kiểm định. Hãy mở rộng bản đồ gọn trước. Các hàm phạm vi dựa vào tính toàn vẹn của bản đồ và không kiểm định lại nó.

`rangeOf(map, from, to)` trả về một `Span` với các khóa `from`, `to`, `byteStart`, `byteEnd`, `utf16Start`, `utf16End`. 4 giá trị cuối là `B(from)`, `B(to)`, `U(from)`, `U(to)`. Tại một biên khác 0, đọc điểm cuối của ô đứng trước.

`boundaryAt(map, axis, offset)` nhận `"byte"` hoặc `"utf16"`. Kiểm tra độ lệch so với tổng tương ứng, theo nghĩa bao gồm. Trả về 0 tại 0. Nếu không, tìm ô đầu tiên có điểm cuối trên trục đó lớn hơn hoặc bằng độ lệch. Chỉ trả về chỉ số của nó cộng 1 khi bằng nhau. Một độ lệch nằm bên trong sẽ thất bại mà không làm tròn.

Đối với `"Я 🍀\r\n"`, kết quả gọn là `"21411"`. Biên cuối là 5, tại byte 9 và đơn vị UTF-16 6.

| Ô | Vô hướng | Byte | Đơn vị UTF-16 |
| --- | --- | --- | --- |
| 0 | U+042F | [0,2) | [0,1) |
| 1 | U+0020 | [2,3) | [1,2) |
| 2 | U+1F340 | [3,7) | [2,4) |
| 3 | U+000D | [7,8) | [4,5) |
| 4 | U+000A | [8,9) | [5,6) |

Khoảng byte `[3,7)` giải mã thành cùng chuỗi như lát cắt JavaScript `source.slice(2,4)`. Độ lệch UTF-16 3 rơi vào bên trong cặp thay thế. Nó không hợp lệ như một biên dù biên vô hướng 3 có tồn tại.

## 5. Chỉnh sửa có thể đảo ngược

### Phiên và thao tác

`openBytes(bytes)` và `openText(text)` áp dụng cùng các quy tắc đầu vào như phần lõi. Một phiên mới giữ toàn bộ `record`, một mảng đã sắp xếp rỗng `edits`, hai ngăn xếp lịch sử rỗng `past` và `future`, cùng các số đếm bằng 0 `undoCount` và `redoCount`, theo đúng thứ tự đó sau phần đầu chỉnh sửa. Chỉ truyền các phiên do mô-đun trả về. Nạp dữ liệu đã lưu qua `deserialize`.

Một chỉnh sửa có các khóa theo thứ tự `kind`, `from`, `to`, tiếp theo là `value` đúng tại nơi bắt buộc. Một đích xóa chỉ có `from` và `to`. Cả hai chỉ số luôn trỏ tới bản ghi gốc.

| `kind` | Phạm vi bắt buộc | `value` | Đầu ra |
| --- | --- | --- | --- |
| `hide` | `from < to` | Không có | Chuỗi rỗng |
| `slot` | `from < to` | Không có | `[ ___ ]` |
| `replace` | `from < to` | Bắt buộc | Chuỗi được cung cấp |
| `insert` | `from = to` | Bắt buộc | Chuỗi được cung cấp |

Yêu cầu một chuỗi nguyên thủy không rỗng, đúng khuôn dạng cho mỗi giá trị được cung cấp. Dùng `hide` để không phát ra gì. Hằng số `PLACEHOLDER` gồm bảy vô hướng ASCII, ở hệ hex là `5B 20 5F 5F 5F 20 5D`. Ô chưa điền của phần lõi chỉ mang tọa độ. Thao tác `slot` tường minh phát ra phần giữ chỗ đúng một lần cho toàn bộ phạm vi của nó. Giữ nguyên loại ngay cả khi phần thay thế viết thành `[ ___ ]` hoặc lặp lại nguồn đúng y hệt. Không ký tự nguyên văn nào trong nguồn tự kích hoạt một chỉnh sửa.

### Giao dịch nguyên tử

`commit(s, {remove, add})` nhận hai mảng bắt buộc. Ít nhất một mảng phải chứa một mục. Áp dụng các bước sau như một đơn vị duy nhất.

1. Kiểm tra hình dạng thao tác và cả hai mảng. Xác thực và sao chép các đích theo thứ tự đầu vào, rồi đến các chỉnh sửa đi vào. Kiểm tra từng hình dạng trước khi kiểm tra giới hạn của nó, rồi kiểm tra phạm vi của thao tác và mọi giá trị nếu có.
2. Sắp xếp mỗi bản sao theo `from` tăng dần, phá hòa bằng `to` tăng dần. Ghép từng mục xóa đúng một lần với các chỉnh sửa đang hoạt động hiện có bằng cả hai đầu mút. Đích thiếu và đích lặp đều thất bại, kể cả khi cùng một đích xuất hiện trong `add`.
3. Gộp các chỉnh sửa còn lại với các mục thêm vào và sắp xếp theo cùng quy tắc. Với mỗi cặp liên tiếp `a, b`, bác bỏ `b.from < a.to` hoặc các cặp đầu mút giống hệt nhau. Điều này bác bỏ các phạm vi giao nhau, một phép chèn nằm hẳn bên trong một phạm vi đã bị tiêu thụ và hai phép chèn tại cùng một điểm.
4. Khi thành công, trả về một phiên mới với kế hoạch đó, cùng bản ghi gốc và một mục lịch sử mới chứa đầy đủ các chỉnh sửa đã xóa và đã thêm. Xóa ngăn xếp làm lại của phiên mới. Một thất bại để nguyên toàn bộ phiên trước đó, không có thay đổi dở dang.

Các khoảng kề nhau được phép. Tại một biên chung, thứ tự đầu ra là khoảng bên trái, phép chèn, rồi khoảng bên phải. Để chèn nhiều vô hướng tại một điểm, gửi một chuỗi. Để thay đổi một chỉnh sửa đang hoạt động, hãy xóa đúng đích của nó và thêm chỉnh sửa mới trong cùng một giao dịch. Một giao dịch thành công được tính là một bước ngay cả khi văn bản dự phóng vẫn y hệt.

### Lịch sử

Bản cài đặt tham chiếu đóng băng map, phiên, chỉnh sửa, liên kết lịch sử, bản dự phóng và các mảng cùng đối tượng thành phần của chúng. Nó không giữ phiên hiện tại ẩn nào. Mỗi ngăn xếp là `null` hoặc một liên kết với `change`, `next`, `depth`. Một thay đổi chứa `removed` và `added`. Độ sâu bằng 1 cộng với độ sâu của liên kết kế tiếp, dùng 0 cho ngăn xếp rỗng. Các số đếm bằng đúng độ sâu tương ứng. Các phiên cũ vẫn dùng được trên các nhánh khác nhau.

| Lời gọi | Kết quả |
| --- | --- |
| `apply(s, ...edits)` | Một giao dịch không có mục xóa. Yêu cầu ít nhất một chỉnh sửa. |
| `revert(s, from, to)` | Một lần xóa có thể hoàn tác của đúng đích đang hoạt động. |
| `reset(s)` | Một lần xóa có thể hoàn tác của mọi chỉnh sửa đang hoạt động. Trả về `s` không đổi khi không có chỉnh sửa nào đang hoạt động. |
| `undo(s)` | Gỡ các mục thêm của bước cuối, khôi phục các mục xóa của nó và chuyển bước đó từ quá khứ sang tương lai. |
| `redo(s)` | Áp dụng lại bước tương lai kế tiếp và chuyển nó trở lại quá khứ. |

Nếu ngăn xếp tương ứng rỗng, `undo` hoặc `redo` trả về cùng đối tượng phiên. Một lần đặt lại khi không có chỉnh sửa đang hoạt động cũng giữ nguyên mọi bước làm lại.

## 6. Dự phóng một biến thể

`project(s)` trả về phần đầu chỉnh sửa, tiếp theo là `text` và `spans`. Mỗi đoạn trong `spans` có các khóa theo thứ tự `kind`, `source`, `view`. Cả `source` và `view` đều là một `Span` như đã quy định ở §4, mỗi cái được đo trên chính chuỗi của nó. Chuỗi gốc vẫn nằm trong `s.record.source`.

Bắt đầu với con trỏ gốc ở 0 và cả ba độ lệch khung nhìn đều ở 0. Duyệt các chỉnh sửa đang hoạt động đã sắp xếp. Phát ra một đoạn `keep` cho mọi khoảng trống không rỗng giữa con trỏ và chỉnh sửa kế tiếp. Sao chép nguyên xi khoảng trống đó. Phát ra một đoạn cho mỗi chỉnh sửa theo §5, rồi đặt con trỏ thành `to` của nó. Sau chỉnh sửa cuối cùng, sao chép mọi phần đuôi không rỗng thành một `keep`. Với mỗi lần phát ra, lấy các độ lệch gốc từ bản ghi và tăng các độ lệch khung nhìn theo số lượng vô hướng, độ dài UTF-8 và độ dài UTF-16 của chuỗi được phát ra. Nối các chuỗi đó theo thứ tự để tạo ra `text`.

Cả hai chuỗi đều được bao phủ liên tục. Giữ nguyên khoảng nguồn rỗng cho mỗi phép chèn và khoảng khung nhìn rỗng cho mỗi phạm vi bị ẩn. Giữ riêng các thao tác kề nhau. Một nguồn rỗng không đổi cho ra `text: ""` và `spans: []`.

### Ví dụ dự phóng

Bắt đầu với cùng năm ô như ở §4. Phát ra một ô cho vô hướng đầu tiên, chèn một dấu chấm than, ẩn dấu cách và thay cỏ ba lá bằng `"e\u0301"`. Biến thể là `"[ ___ ]!e\u0301\r\n"`. Hai cột cuối cùng đếm các độ lệch trong biến thể.

| Loại | Giá trị vô hướng trong bản gốc | Giá trị vô hướng trong bản hiển thị | Byte trong bản hiển thị | Đơn vị mã UTF-16 trong bản hiển thị |
| --- | --- | --- | --- | --- |
| `slot` | [0,1) | [0,7) | [0,7) | [0,7) |
| `insert` | [1,1) | [7,8) | [7,8) | [7,8) |
| `hide` | [1,2) | [8,8) | [8,8) | [8,8) |
| `replace` | [2,3) | [8,10) | [8,11) | [8,10) |
| `keep` | [3,5) | [10,12) | [11,13) | [10,12) |

### Di chuyển một biên giữa các chuỗi

`mapBoundary(p, axis, offset)` nhận một bản dự phóng từ `project` và một **biên vô hướng** trên `"source"` hoặc `"view"`. Kiểm tra giới hạn ở phía được yêu cầu. Trả về `{min, max, exact}` ở phía đối diện. Ở đây cả hai giới hạn đều được tính gồm.

Với một truy vấn `x`, duyệt mọi đoạn mà khoảng được truy vấn của nó bắt đầu tại hoặc trước `x` và kết thúc tại hoặc sau `x`. Bao gồm cả hai hàng xóm tại một biên chung và mọi đoạn co sụp tại đó. Gọi `a,b` là các đầu mút được truy vấn và `c,d` là các đầu mút phía đối diện. Dùng quy tắc áp dụng đầu tiên.

| Trường hợp | Các biên đóng góp ở phía đối diện |
| --- | --- |
| `keep` | Biên đơn `c + (x - a)` |
| `a = b` | Toàn bộ `[c,d]` |
| `x = a` | Chỉ `c` |
| `x = b` | Chỉ `d` |
| Bên trong một chỉnh sửa | Toàn bộ `[c,d]` |

Lấy giá trị nhỏ nhất và lớn nhất trong các giá trị đóng góp. Đặt `exact` thành `min === max`. Khi không có đoạn nào, 0 ánh xạ đúng thành 0. Trong bảng trên, biên nguồn 1 ánh xạ tới các biên khung nhìn từ 7 đến 8. Biên khung nhìn 8 ánh xạ ngược lại tới các biên nguồn từ 1 đến 2. Một kết quả đơn chỉ mô tả một vị trí. Tuyệt đối không suy ra sự tương ứng giữa từng ký tự riêng lẻ bên trong một phần thay thế, ngay cả khi độ dài bằng nhau.

## 7. Lưu và khôi phục một phiên

`serialize(s)` trả về một chuỗi JSON chứa tiêu đề chỉnh sửa, `source`, `steps`, `cursor` theo đúng thứ tự. Ghi đầy đủ chuỗi gốc. Liệt kê các bước đã áp dụng theo thứ tự cũ nhất trước, rồi đến các bước còn lại theo thứ tự làm lại. Mỗi bước chứa `remove` và `add`, mỗi phần được sắp xếp như trong §5. Ghi các chỉnh sửa bị loại bỏ chỉ bằng đích, còn phần thêm vào thì ghi đầy đủ chỉnh sửa. Con trỏ bằng số bước đã áp dụng. Một ô đã áp dụng vào ô duy nhất của `"Я"` cho ra

```json
{"protocol":"beforeword/transform/1.0","status":"RECORD_ONLY","authority":"NONE","finalMeaningAllowed":false,"encoding":"UTF-8","source":"Я","steps":[{"remove":[],"add":[{"kind":"slot","from":0,"to":1}]}],"cursor":1}
```

`deserialize(json)` đòi hỏi một chuỗi nguyên thủy. Phân tích JSON, kiểm tra đúng chính xác tiêu đề và tập trường, yêu cầu một mảng bước và một con trỏ hợp lệ trong `[0, steps.length]`. Mở nguồn gốc, cam kết **mọi** bước theo tuần tự, kể cả tất cả các bước sau con trỏ, rồi hoàn tác về con trỏ. Cùng cách sắp xếp áp dụng khi cam kết cũng áp dụng khi nhập. Một bước tương lai sai làm mất hiệu lực toàn bộ tệp. Một tệp hợp lệ tái dựng các chỉnh sửa đang hoạt động và cả hai hướng lịch sử.

`originalBytes(s)` gọi `restore(s.record)`. Nó kiểm tra và sao chép bản gốc bất kể các chỉnh sửa đang hoạt động. Với mọi phiên, bản gốc có thể được khôi phục trước hoặc sau khi lưu, mở lại, hoàn tác hoặc đặt lại.

**Một phiên đã lưu chứa bản gốc, các đoạn bị ẩn, các giá trị đã bị thay thế trong những bước được giữ lại và các chỉnh sửa có thể làm lại.** Với một bản xuất biến thể thuần, chỉ xuất `project(s).text`. Nói chung, cả văn bản lẫn phép chiếu đều không cung cấp đủ dữ liệu để đảo ngược một thay đổi. Việc ẩn và thay thế không đem lại bất kỳ bảo đảm ẩn danh nào. Một lịch sử nhất quán nội bộ vẫn có thể mô tả một nguồn khác.

## 8. Lỗi

Một `RecordError` có một `code` và một `offset` tính từ 0. Thông điệp của nó chỉ là mã nếu độ lệch là null, nếu không thì là `code@offset`. Các lỗi tương tự cũng áp dụng cho các lời gọi trực tiếp tới lớp chỉnh sửa khi thích hợp.

| Mã | Điều kiện bị từ chối | Độ lệch |
| --- | --- | --- |
| `INVALID_UTF8` | Chuỗi byte sai khuôn dạng đầu tiên, gồm cả mã hóa quá dài, bị cắt cụt, surrogate và ngoài phạm vi | Byte đầu tiên của nó trong khung nhìn đầu vào |
| `INVALID_UTF16` | Surrogate đơn lẻ đầu tiên trong nguồn hoặc giá trị chỉnh sửa | Chỉ số UTF-16 trong chuỗi đó |
| `INVALID_BYTES` | Sai kiểu khung nhìn, khung nhìn đã tách rời hoặc vượt biên | `null` |
| `SHARED_BYTES` | Khung nhìn byte được chống lưng bởi vùng nhớ dùng chung | `null` |
| `INVALID_STRING` | Bộ điều hợp chuỗi nguồn nhận một chuỗi không nguyên thủy hoặc một kiểu khác | `null` |
| `INVALID_MAP` | Ánh xạ đầy đủ không hợp lệ để khôi phục hoặc ánh xạ rút gọn không hợp lệ để khai triển | `null` |
| `INVALID_RANGE` | Trục không xác định, chỉ số không hợp lệ, khoảng đảo ngược hoặc cận nằm ngoài chuỗi của nó | `null` |
| `NOT_BOUNDARY` | Độ lệch byte hoặc UTF-16 trong phạm vi nằm bên trong một vô hướng trong `boundaryAt` | Độ lệch bị từ chối trên trục đó |

Một `TransformError` mang mã làm thông điệp và không có trường độ lệch.

| Mã | Điều kiện bị từ chối |
| --- | --- |
| `INVALID_EDIT` | Sai trường hoặc mảng, giao dịch rỗng, loại không xác định, phạm vi không tương thích, giá trị thiếu, rỗng, sai kiểu hoặc bị cấm |
| `MISSING_EDIT` | Đích loại bỏ vắng mặt hoặc lặp lại |
| `OVERLAP` | Kế hoạch kết hợp vi phạm §5 sau khi loại bỏ |
| `INVALID_SESSION` | Sai kiểu đầu vào, cú pháp JSON, tiêu đề, hình dạng, con trỏ, nguồn hoặc bất kỳ bước không hợp lệ nào trong khi nhập |

Ví dụ, một khoảng rỗng trong phạm vi là hợp lệ đối với `insert` và cho ra `INVALID_EDIT` đối với `hide`. Hai đầu mút đảo ngược cho ra `INVALID_RANGE`. Trong quá trình `deserialize`, lỗi cú pháp, bản ghi và biến đổi trở thành `INVALID_SESSION`.

## 9. Ví dụ về tính phù hợp

Chạy độc lập từng khối JavaScript bằng Node.js 24. Lưu khối đó thành `example.mjs` cạnh thư mục `dist` đã giải nén và chạy `node example.mjs` từ thư mục gốc đó. Các ví dụ dùng những mô-đun đã dựng và thư viện khẳng định của Node. Một lần chạy thành công sẽ kết thúc mà không có đầu ra.

### Dựng lại một bản ghi và kiểm tra mọi biên

```js
import assert from "node:assert/strict";
import {
  beforeword, fromString, restore, isRecordMap,
  structureOnly, compactStructure, expandStructure,
  rangeOf, boundaryAt
} from "./dist/record.js";

const bytes = Uint8Array.of(0xd0, 0xaf, 32, 0xf0, 0x9f, 0x8d, 0x80, 13, 10);
const m = beforeword(bytes);
assert.deepEqual(m, fromString("Я 🍀\r\n"));
const copy = JSON.parse(JSON.stringify(m));
assert.ok(isRecordMap(copy));
assert.deepEqual(restore(copy), bytes);
const compact = compactStructure(bytes);
assert.equal(compact.widths, "21411");
const geometry = expandStructure(compact);
assert.deepEqual(geometry, structureOnly(bytes));
assert.deepEqual(rangeOf(m, 2, 3), {
  from: 2, to: 3, byteStart: 3, byteEnd: 7, utf16Start: 2, utf16End: 4
});
for (let i = 0; i <= m.cells.length; i++) {
  const edge = rangeOf(geometry, i, i);
  assert.equal(boundaryAt(m, "byte", edge.byteStart), i);
  assert.equal(boundaryAt(m, "utf16", edge.utf16End), i);
}
assert.throws(() => boundaryAt(m, "utf16", 3),
  {code: "NOT_BOUNDARY", offset: 3});
assert.throws(() => beforeword(Uint8Array.of(65, 0xe1, 0x80, 32)),
  {code: "INVALID_UTF8", offset: 1});
assert.throws(() => fromString("🍀\ud800"),
  {code: "INVALID_UTF16", offset: 2});
copy.cells[0].codePoint = "U+42F";
assert.equal(isRecordMap(copy), false);
assert.throws(() => restore(copy), {code: "INVALID_MAP", offset: null});
```

### Sửa lại một chỉnh sửa và mở lại nhánh làm lại

```js
import assert from "node:assert/strict";
import {
  openText, apply, commit, undo, redo, reset, revert,
  project, mapBoundary, serialize, deserialize, originalBytes
} from "./dist/index.js";

const source = "Я 🍀\r\n";
const start = openText(source);
const a = apply(start,
  {kind: "replace", from: 2, to: 3, value: "e\u0301"},
  {kind: "hide", from: 1, to: 2},
  {kind: "insert", from: 1, to: 1, value: "!"},
  {kind: "slot", from: 0, to: 1}
);
const p = project(a);
assert.equal(p.text, "[ ___ ]!e\u0301\r\n");
assert.deepEqual(p.spans.map(x => x.kind),
  ["slot", "insert", "hide", "replace", "keep"]);
assert.deepEqual(mapBoundary(p, "source", 1), {min: 7, max: 8, exact: false});
assert.deepEqual(mapBoundary(p, "view", 8), {min: 1, max: 2, exact: false});
assert.throws(() => apply(a, {kind: "insert", from: 1, to: 1, value: "!"}),
  {code: "OVERLAP"});
const b = commit(a, {
  remove: [{from: 0, to: 1}],
  add: [{kind: "replace", from: 0, to: 1, value: "[ ___ ]"}]
});
assert.equal(project(b).text, p.text);
assert.equal(project(b).spans[0].kind, "replace");
const saved = serialize(undo(b));
const c = deserialize(saved);
assert.equal(c.redoCount, 1);
assert.equal(serialize(redo(c)), serialize(b));
assert.deepEqual(originalBytes(c), new TextEncoder().encode(source));
assert.equal(project(reset(c)).text, source);
assert.equal(revert(c, 1, 1).redoCount, 0);
assert.equal(project(start).text, source);
const bad = JSON.parse(saved);
bad.steps[1].add[0].value = "";
assert.throws(() => deserialize(JSON.stringify(bad)), {code: "INVALID_SESSION"});
```

### Kiểm tra cho một cách cài đặt độc lập

Đối với phần lõi, so sánh mọi giá trị trường và thứ tự mảng. Để trao đổi đồng nhất từng byte, ngoài ra hãy so sánh cả phép tuần tự hóa ở §3. Xác minh việc khôi phục đối với đầu vào hợp lệ và vị trí từ chối chính xác đối với đầu vào sai dạng. Bao gồm dãy rỗng, các mảng con, U+FEFF, U+FFFD, mọi chuyển tiếp độ rộng, dấu kết hợp, các scalar bổ sung và các ký tự điều khiển được nhúng. So sánh phép khai triển với cách dựng trực tiếp và kiểm tra cả hai trục nghịch đảo tại mọi biên và mọi độ lệch bên trong.

Đối với lớp chỉnh sửa, so sánh văn bản, thứ tự đoạn và cả sáu tọa độ ở mỗi phía. Xác minh việc từ chối theo tính nguyên tử, các khoảng kề nhau, các phép chèn ở cả hai đầu, hoàn tác và làm lại của các lần xóa và thêm đồng thời, thay thế nhánh và phát lại vượt quá con trỏ. Việc ẩn toàn bộ nguồn không rỗng phải để lại một khung nhìn rỗng mà biên duy nhất của nó ánh xạ tới `{min: 0, max: n, exact: false}`. Với một nguồn rỗng không đổi, kết quả tại 0 là `{min: 0, max: 0, exact: true}`. Một lịch sử tham chiếu được tạo bởi `serialize` phải vượt qua `serialize(deserialize(history))` mà không thay đổi.

## 10. Giới hạn tích hợp

Các mô-đun hoạt động trong bộ nhớ mà không cần từ điển, mô hình, miền địa phương, mạng, DOM, đồng hồ hay dịch vụ lưu trữ. Việc dựng từ byte lấy một ảnh chụp và quét đầu vào. Các ánh xạ khai triển cấp phát một ô và một khe cho mỗi giá trị vô hướng. Việc dựng gọn cũng dùng một bộ đệm byte tạm thời nhiều nhất 4.096 byte ngoài ảnh chụp và kết quả. Việc dựng, kiểm tra tính hợp lệ và khôi phục một bản ghi đều cần công việc tuyến tính. Trên một ánh xạ khai triển, `rangeOf` dùng thời gian hằng số và `boundaryAt` dùng tìm kiếm nhị phân.

Các chỉnh sửa dùng chung bản ghi gốc và dựng một mảng hoạt động đã sắp xếp. Lịch sử lưu các thay đổi theo từng bước. Chi phí phát lại phụ thuộc vào mọi kế hoạch trung gian. Công việc chiếu bao gồm văn bản đầu ra và các đoạn. Ánh xạ biên dùng tìm kiếm nhị phân và đi qua mọi đoạn chạm tới, có thể là tất cả chúng khi các khoảng co sụp. Các giới hạn thời gian chạy đối với mảng, chuỗi và bộ nhớ đều được áp dụng. Hãy đặt giới hạn cho đầu vào và lịch sử không đáng tin cậy trong ứng dụng tích hợp. Giao thức không quy định cắt ngắn hay kích thước trang.

Bảo đảm bắt đầu từ đầu vào được cung cấp. Một điều khiển biểu mẫu, bộ phân tích cú pháp HTML hoặc bước trích xuất có thể đã làm thay đổi một dòng. Để so sánh byte gốc của tệp, hãy truyền trực tiếp các byte đó. Một độ lệch văn bản DOM áp dụng cho đúng nút được dùng làm nguồn. Một trang có nhiều nút cần một ánh xạ riêng.

Quy trình đọc cũng áp dụng cho ngôn ngữ của đặc tả này. Toàn bộ ngôn ngữ đều là quy ước đã học, kể cả “bản ghi”, “nguồn”, “chính xác”, “thẩm quyền”, giá trị `RECORD_ONLY` của trường `status` và tên “beforeword”. Một phép so sánh thành công báo cáo sự phù hợp theo các quy tắc đã nêu. Không từ nào trong báo cáo đó trở thành thứ nó gọi tên.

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
