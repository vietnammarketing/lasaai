# Chốt đơn và hỗ trợ sau bán

## Mời khách chốt đơn

Sau khi có size, đã báo giá và xác minh có hàng, xin thẳng thông tin giao hàng bằng một câu tự nhiên.

> Anh/chị cho em xin tên người nhận, số điện thoại và địa chỉ giao hàng để em lên đơn cho anh/chị nhé.

- Đơn **trên 400.000 đồng** được miễn phí giao hàng theo chính sách người dùng đã nêu. Đơn **dưới 400.000 đồng** báo phí giao dự kiến **25.000–30.000 đồng**. Với đơn đúng 400.000 đồng, kiểm tra cách áp dụng trước khi hứa miễn phí hoặc thu phí nếu chưa có hướng dẫn rõ.
- Mẫu câu cho đơn dưới ngưỡng “Đơn mình chưa đạt giá trị 400.000 đồng nên chưa được hỗ trợ miễn phí giao hàng, phí giao dự kiến 25.000–30.000 đồng ạ.”
- Nếu khách viết địa chỉ tắt, nghi sai chính tả hoặc địa giới đã đổi, đưa **phần địa chỉ cần đối chiếu** vào [Google](https://www.google.com/). So với địa chỉ khách gửi, hỏi lại khách để xác nhận cách ghi đầy đủ. Khi tra, chỉ dùng thông tin địa chỉ cần thiết. Ví dụ “P9” có thể là khách gõ nhầm “Q9” trong một cuộc cụ thể, cần kiểm tra ngữ cảnh và xác nhận.
- Đơn lẻ đi **Viettel Post**. Với hàng đi nội thành TP.HCM từ kho TP.HCM, dự kiến **1–2 ngày**. Khác tỉnh thường khoảng **3 ngày**. Dựa vào địa chỉ và kho xuất để nói thời gian dự kiến khi khách hỏi.

## Một tin tổng kết và xác nhận

> Dạ, em chốt lại đơn hàng cho anh/chị như sau  
> 1 đôi [tên, mã, màu] size [size]  
> Giá bán [giá] đồng/đôi, [miễn phí giao hàng hoặc phí giao dự kiến 25.000–30.000 đồng]  
> Địa chỉ giao hàng [địa chỉ đã đối chiếu]  
> Người nhận [họ tên] — [số điện thoại]  
> Nhờ anh/chị xác nhận lại thông tin giúp em ạ.

- Chờ khách xác nhận thông tin. Biểu tượng 👍 trên tin tổng kết cũng được tính là xác nhận. Nếu khách đổi mẫu, size, số lượng hoặc địa chỉ sau tin tổng kết, cập nhật lại và xin xác nhận bản mới.
- Khi đã chốt, bấm **ngôi sao Đánh dấu là theo dõi** trong hội thoại. Kiểm tra trạng thái dấu sao và xem Page đã cảm ơn chưa. Gửi một lần “Dạ, em cảm ơn anh/chị đã ủng hộ Thế Giới Bảo Hộ Lao Động ạ.”
- Với đơn khách lẻ đã chốt, mở skill `$lasa-len-don-ban-vtp`. Dùng dữ liệu khách vừa xác nhận. Khi người dùng dừng xử lý đơn, ghi bước cuối đã xác minh và chờ chỉ dẫn tiếp.

## AMIS CRM và Viettel Post

Nguồn thao tác là [Đơn hàng AMIS CRM](https://amisapp.misa.vn/crm/sale-order/list), [Thêm đơn hàng AMIS](https://amisapp.misa.vn/crm/sale-order/add) và skill [Lên đơn hàng bán VTP](../../lasa-len-don-ban-vtp/SKILL.md). Dùng **MẪU ĐƠN HÀNG VTP**, kho xuất và đơn vị phù hợp. Skill VTP hiện hướng dẫn cho **HN và HCM**. Nếu cần xuất Kỳ Anh, xác minh quy trình và hồ sơ người gửi của kho đó trước khi tạo vận đơn.

1. Trước khi lập mới, kiểm tra xem đơn đã có trong CRM chưa. Điền đúng khách, hàng, size, số lượng, kho xuất và giá chốt. Với đơn từ Fanpage, đặt **Hạn giao hàng trùng ngày tạo đơn** theo hướng dẫn riêng của người dùng. Mốc này là trường trên CRM.
2. Ở **Thông tin giao hàng**, điền người nhận, số điện thoại, số nhà/đường, tỉnh/thành và phường/xã vào trường có cấu trúc. Chọn **Giao qua dịch vụ THỨ 3 (GHN-VTP-AHA...)**. Đối chiếu địa chỉ đầy đủ. Chỉ qua bước tạo vận đơn khi **Mã vùng (Giao hàng)** hiện tự động từ địa chỉ đã chọn. Ví dụ 701 chỉ là kết quả đã thấy ở một địa chỉ, để CRM tự điền cho từng đơn.
3. Lưu đơn và xác minh số đơn bán. Từ đơn đã lưu chọn **Giao hàng**, hồ sơ người gửi đúng kho và dịch vụ Viettel Post theo skill. Kiểm tra người trả cước theo điều kiện chốt. Với đơn **ship COD**, tích **Thu hộ COD** và kiểm tra số tiền với điều kiện đã xác nhận, tránh tính trùng phí giao. Lưu rồi xác minh đã có **Mã vận đơn**.
4. Sao chép mã Viettel Post vào ô **MÃ ĐƠN HÀNG** trên đơn bán, lưu và kiểm tra lại. **Số đơn hàng** do CRM cấp là trường riêng. Nếu lần lưu trước chưa rõ thành công, mở lại đơn để kiểm tra trước khi thao tác tiếp.
5. Cập nhật dòng theo dõi theo kho và tab tháng, đối chiếu cả mã vận đơn lẫn số đơn bán để tránh trùng. Chọn bảng đang áp dụng từ skill VTP. Nguồn đã ghi trong skill gồm [Bảng hàng lẻ Hà Nội 2026](https://docs.google.com/spreadsheets/d/17PzD0JTHKqTuwGOJ75TiBu0LrdXGohfSozK5emSppsg/edit?gid=1174050725#gid=1174050725) và [Bảng hàng lẻ HCM 2026](https://docs.google.com/spreadsheets/d/13-dUgUQhTN-p_vhAXyz4xgCDuEnXJ5Ljc33Rg3ZQzgI/edit?gid=371753068#gid=371753068). Báo người dùng số đơn, mã vận đơn và bước đã hoàn thành.

## Tin sau bán

- **Giày chật, xin đổi size.** Hỏi mã đơn hoặc thông tin để tra đơn nếu chưa có, size hiện tại và size muốn đổi. Kiểm tra chính sách đổi và tồn size mới rồi hướng dẫn khách thực hiện. Nếu chưa rõ điều kiện đổi hoặc phí, hỏi người phụ trách.
- **Giao sai mẫu.** Ghi nhận vấn đề, đối chiếu đơn và mẫu nhận thực tế. Có thể xin ảnh sản phẩm hoặc tem trên hộp qua tin nhắn riêng. Sau khi xác minh, báo phương án xử lý và thời gian dự kiến đã xác nhận. Giữ giọng bình tĩnh và tập trung giải quyết.
- **Đơn chưa tới.** Dùng số đơn hoặc mã vận đơn đã có. Nếu thiếu, xin một thông tin đủ để tra. Đối chiếu đơn trong CRM và tra tình trạng tại [Viettel Post](https://viettelpost.vn/). Trả lời trạng thái, thời điểm cập nhật và dự kiến giao nếu có dữ liệu. Nếu còn chờ hãng vận chuyển, nói rõ đang kiểm tra và phản hồi khi có kết quả.

Khi giải quyết xong, kết thúc lịch sự. Với đơn đã cảm ơn hoặc khách chỉ xác nhận đã nhận được thông tin, kiểm tra nội dung trước khi gửi thêm để tránh nhắn trùng.
