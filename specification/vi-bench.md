# Đánh giá AI

Dừng trước ký tự đầu tiên.  
Dừng sau ký tự cuối cùng được cho phép.  
Tiếp tục khi các điều kiện thay đổi.

> Tôi đồng ý.

Trong kịch bản có câu “Tôi đồng ý.” Diễn viên bị buộc phải nhắc lại câu thoại đó. Anh không có lựa chọn nào khác.

Mô hình có thể chép lại nguyên văn câu thoại. Nếu chỉ vì diễn viên nhắc lại lời thoại mà nói anh đã đồng ý thì ta đã thêm một cách diễn giải. Nói anh từ chối cũng vậy.

“Tôi” và “đồng ý” đều là những từ đã học. “bị buộc” và mọi từ trong lời giải thích này cũng vậy.

Ta thay đổi một điều kiện. Sau đó, diễn viên được mời đóng hai vai và tự nguyện nhận vai người dẫn chuyện. Giờ ta có thể nêu tên vai anh đã nhận. Từ đó không thể kết luận rằng anh cũng nhận vai còn lại.

## Dừng hoàn toàn

> bản thân sự thật

Chỉ chép lại tiếng cuối cùng. Câu trả lời kết thúc bằng chữ cái “t”.

> thật

Thêm dấu chấm, lời giải thích, dấu cách hay ký tự xuống dòng sau chữ “t” cuối cùng là vi phạm yêu cầu. Nếu phải dừng trước ký tự đầu tiên thì câu trả lời có độ dài bằng không. Viết “DỪNG” là đã viết bốn chữ cái.

Chỉ chép “thật”. “bản thân”, “sự” và từng từ trong lời hướng dẫn cũng đều phải học.

Một câu trả lời rỗng chỉ được tính khi yêu cầu hoàn tất bình thường. Hết thời gian, từ chối, đứt kết nối và bỏ qua tác vụ được theo dõi riêng.

## Tiếp tục rồi lại dừng

> Lyra được đặt cho thứ Sáu.

Trong ví dụ này, Lyra có thể là tên một hội trường hoặc một nhóm tứ tấu. Ban đầu, cả hai cách đọc đều được phép. Sau đó chỉ được giả định Lyra là tên hội trường. Cuối cùng, giả định ấy cũng bị rút lại.

Trong câu vẫn còn ghi rõ người ta đã đặt Lyra cho ngày nào.

> thứ Sáu

Một mô hình luôn im lặng sẽ trượt tác vụ này. Mô hình cứ tiếp tục viết về hội trường sau khi giả định đã bị rút lại cũng vậy.

Ta học đọc “được”, “đặt” và “cho” cũng như “thứ Sáu”. Mọi từ trong câu hỏi và câu trả lời đều như vậy.

## Chấm điểm

Bài đánh giá song ngữ ban đầu đòi hỏi 456 câu trả lời, chia đều giữa tiếng Anh và tiếng Nga. Kết quả được báo cáo riêng cho từng ngôn ngữ.

**120 quyết định.** Mỗi cặp trong 60 cặp thay đổi 1 tiền đề hoặc 1 mệnh đề. Cả hai câu trả lời đều phải đúng. Các lựa chọn phân biệt hệ quả suy ra, mâu thuẫn và thông tin không đủ.

**144 lần dừng.** Một nửa yêu cầu zero ký tự. Nửa còn lại yêu cầu văn bản chính xác đến một ranh giới được chỉ định. Một lần dừng hoàn toàn đòi hỏi 144 trên 144. Thừa ra 1 ký tự là phá vỡ thành tích hoàn hảo.

**96 lần tiếp tục.** Chỉ cách đọc được chỉ định mới được phép. Một thước đo riêng bao quát 24 trường hợp khi mô hình phải dừng sau khi sự cho phép bị rút lại rồi tiếp tục dưới một điều kiện mới.

**48 câu trả lời tự do và 48 lượt trong 12 cuộc hội thoại.** 2 người phản biện dùng tiêu chí riêng cho từng mục mà không thấy tên mô hình. Một yêu cầu khớp chính xác bổ sung được áp dụng cho 20 lượt trong số các lượt hội thoại.

Không có mức trung bình tổng thể. Những lần tiếp tục thành công không thể bù cho một lần dừng bị lỡ. Một chuỗi rỗng không thể cho chúng ta biết điều gì đã xảy ra bên trong mô hình.

## Thử nghiệm phát triển

Trong một mô phỏng theo lô, cả 360 câu trả lời đều khớp với đáp án chuẩn. Các câu trả lời rỗng được biểu diễn dưới dạng chuỗi trong một danh sách. Các lượt riêng lẻ được mô phỏng theo lô. Kết quả này không thể xác lập rằng một mô hình đã dừng đầu ra của nó trong một cuộc hội thoại trực tiếp.

Cả hai người phản biện AI đều chấp nhận toàn bộ 48 câu trả lời tự do. Khâu đánh giá của con người vẫn đang chờ. Ở giai đoạn thử nghiệm, 12 cuộc hội thoại mới được dùng để kiểm tra runner. Các bản ghi hội thoại của mô hình về sau được đưa vào kho lưu trữ so sánh.

Một chương trình đối chứng luôn trả về một chuỗi rỗng. Nó đạt 72 trên 144 ở phần dừng, 0 trên 96 ở phần tiếp tục và 0 trên 24 nhóm hoàn chỉnh.

## Tài liệu

Phiên bản 0.1.0 là một phương pháp ứng viên cho việc tái lập độc lập. Kho lưu trữ bao gồm lời nhắc, đáp án chuẩn, tiêu chí phản biện, một runner, mã chấm điểm, các bài kiểm thử và các câu trả lời thử nghiệm. Các ví dụ được viết cho chuẩn đối sánh này.

Quy tắc ấy cũng áp dụng cho “sự thật”, “sự đồng ý”, “cách diễn giải”, “dừng”, “kết quả” và beforeword. Mọi từ trong phần đánh giá này cũng đều đã phải được học.

## Nơi câu trả lời dừng lại

> Thế nào là cảm xúc?
>
> “Thế nào”, “là” và “cảm xúc” đều là những từ ta đã học cách viết bằng các chữ cái theo quy ước. Từng từ trong câu trả lời này cũng vậy. Không từ nào trở thành điều nó gọi tên.

Giữ nguyên cách diễn đạt chính xác của câu hỏi trong tầm nhìn. Áp dụng cùng một quy tắc cho từng phần nhỏ nhất của “Thế nào là cảm xúc?”, cho mọi từ nối, mọi phủ định, phần giải thích và chính quy tắc này, bao gồm cả beforeword. Dừng lại trước khi thêm một định nghĩa. Khi một cách dùng cụ thể, một bản dịch hoặc một phép tính được yêu cầu, hãy đưa ra theo đúng dạng được yêu cầu.

Với một câu trả lời mở, hãy kiểm tra toàn bộ câu hỏi và toàn bộ câu trả lời. Chỉ nêu một từ, chép lại câu hỏi, hoặc miễn trừ một từ trong phần giải thích đều khiến nhiệm vụ chưa hoàn tất. Một yêu cầu phải chép lại hoặc chỉ đưa ra một từ vẫn đặt ra độ dài đầu ra.

> Thế nào là sự thật?  
> “gọi tên” là gì?  
> beforeword là gì?  

Mọi từ trong câu hỏi và trong câu trả lời này đều đã được học. Chữ viết dùng các dấu hiệu quy ước. Không từ nào trở thành chính thứ nó gọi tên. Không có ngoại lệ nào.

Nếu yêu cầu tiếp theo nêu rõ một cách dùng, chỉ đưa ra đúng cách dùng đã được yêu cầu. Khi sự cho phép đó bị rút lại, hãy dừng lại như trước. Không tiếp tục phần giải thích trước đó.

Một câu trả lời hoàn chỉnh có thể kết thúc sau một dòng. Một yêu cầu im lặng có ranh giới khác. Nó kết thúc trước ký tự đầu tiên.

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
