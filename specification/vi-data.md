# 15,000 mảnh · Số lượng ký hiệu và thứ tự

> listen  
> silent

Mỗi dòng chứa 1 l, 1 i, 1 s, 1 t, 1 e và 1 n. Sắp xếp lại các chữ cái sẽ cho ra một dòng khác. Chỉ riêng số lượng không thể cho biết chữ cái nào đứng trước.

Ta có thể đếm các chữ cái. “Ta”, “có thể” và “đếm” cũng là những từ ngữ đã học, như mọi từ trong lời giải thích này.

> `beforeword → drowerofeb → beforeword`

[Tải xuống chỉ mục, bản đồ ký hiệu và các phép kiểm tra ngoại tuyến](https://beforeword.xyz/protocol/files/beforeword-signs-15000.zip)

## Phạm vi bao phủ

Mỗi một trong 15 đợt phát triển từ 53 đến 67 đều dùng 1.000 mảnh. Mỗi đợt gồm 496 mảnh tiếng Anh và 36 mảnh ở mỗi một trong 14 locale khác. Như vậy có 7.440 mảnh tiếng Anh và 540 cho mỗi locale khác. Tiếng Bồ Đào Nha và tiếng Trung mỗi thứ tiếng đều có 2 nhãn locale.

| Chỉ số | Số lượng |
| --- | ---: |
| URL nguồn phân biệt | 3.867 |
| Tên máy chủ | 35 |
| Điểm mã Unicode | 2.900.890 |
| Byte UTF-8 | 3.723.451 |
| Đơn vị mã UTF-16 | 2.900.893 |
| Điểm mã trên mỗi mảnh | 20–919 |

Cả 15.000 chuỗi gốc đều có bản tóm lược SHA-256 riêng biệt. Một số mảnh có thể đến từ cùng một tài liệu. Các bản tóm lược khác nhau không xác lập được những quan sát độc lập.

## Hai bản ghi cho mỗi mảnh

Trong cả hai tệp, `wave` và `index` xác định hàng. Chỉ mục chạy từ 0 đến 999 trong mỗi đợt.

**Chỉ mục** trong `fragments.jsonl` cho biết ngôn ngữ địa phương, URL, mục, độ dài và bản tóm lược của chuỗi UTF-8 chính xác. Với các đợt 53–63, văn bản và locale của 11.000 đầu vào đã được đối chiếu với hồ sơ lưu trữ. Bộ định vị xác định các đoạn văn và, ở nơi có sẵn, các câu. Với các đợt 64–67, bản tóm lược tệp của 1.067 ảnh chụp đầy đủ và toàn bộ 4.000 khoảng byte đã được kiểm tra. Vị trí bắt đầu được tính gồm và vị trí kết thúc được tính loại trừ.

**Các bản đồ** trong `signs.jsonl` cho biết độ rộng byte tại từng vị trí, tần suất của mọi điểm mã và các bản tóm lược của dãy thuận và dãy đảo ngược. Trong lần chạy mới, việc đảo ngược thứ tự điểm mã giữ nguyên số lượng và làm thay đổi bản tóm lược trong cả 15.000 trường hợp. Một lần đảo ngược thứ hai khôi phục lại thứ tự ban đầu. Đảo ngược các điểm mã có thể tách đôi một ký tự hiển thị.

Kho lưu trữ không gồm các đoạn gốc và các ảnh chụp nguồn đầy đủ. Các bản đồ cho thấy số lượng và độ dài. Cách biểu diễn này không bảo đảm tính bảo mật.

## Các phép kiểm tra ngoại tuyến

Từ thư mục đã giải nén, dùng Python 3.10 hoặc mới hơn để kiểm tra cả hai tệp về phạm vi bao phủ, thứ tự, độ dài và tính nhất quán.

```sh
python3 -B validate.py
python3 -B check-signs.py
```

Để so sánh với các đầu vào gốc, dùng một thư mục chứa `wave53.json` đến `wave67.json`. Mỗi tệp là một mảng gồm 1.000 đối tượng với các trường `locale` và `text`.

```sh
python3 -B validate.py --inputs DIR
python3 -B check-signs.py --inputs DIR
node replay.mjs DIR
```

Lệnh cuối cùng dựng lại cả 3 dạng bản ghi, kiểm tra ranh giới, việc khôi phục byte và hoán vị, rồi ghi kết quả vào `replay/`. Để kiểm tra các ảnh chụp nguồn đầy đủ cho các đợt 64–67, dùng `python3 -B validate.py --sources DIR`.

[Lõi](https://beforeword.xyz/protocol/vi/core/) · [Nguồn](https://beforeword.xyz/protocol/vi/sources/) · [Ví dụ đọc](https://beforeword.xyz/protocol/vi/examples/)
