# Ví dụ đối chiếu và phân bổ

Các số trong hai ví dụ dùng để kiểm tra cách tính và trình bày.

## Nhiều lô có cùng mẫu

Đơn Jogger Bestrun S3 cần 350 đôi và ưu tiên HN. HN có 0 đôi có thể đặt ở cả bốn size. HCM cấp được 150 đôi size 40 và 50 đôi size 41, tổng 200 đôi. Còn thiếu 50 đôi size 39 và 100 đôi size 42.

| Tên SP | SL ĐẶT | HCM | HN | Thiếu | Đang về 156 HN | Đang về 158 HN | Đang về 159 HCM |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bestrun S3 size 39 | 50 | 0 | 0 | 50 | 888 | 1.660 | 0 |
| Bestrun S3 size 40 | 150 | 403 | 0 | – | 1.384 | 1.808 | 679 |
| Bestrun S3 size 41 | 50 | 311 | 0 | – | 1.376 | 1.842 | 647 |
| Bestrun S3 size 42 | 100 | 0 | 0 | 100 | 1.120 | 1.588 | 928 |
| **Tổng** | **350** | **714** | **0** | **150** | **4.768** | **6.898** | **2.254** |

Ghi dưới bảng trạng thái thực tế của từng lô theo lần tra. Trong ví dụ này, AMIS hiển thị lô 156 và 158 ở bước kiểm tra chất lượng và chứng nhận hợp quy, lô 159 ở bước làm thủ tục thông quan.

## Hai kho cùng có hàng theo size

Khách cần 40 đôi Worket ZB-142B size 250, ưu tiên HN. Nếu HN có thể đặt 25 đôi và HCM có thể đặt 10 đôi, đề xuất lấy 25 đôi từ HN và bù 10 đôi từ HCM. Giao ngay 35 đôi, thiếu 5 đôi size 250. Nếu size 285 đang dư, số dư đó nằm ở dòng size 285.
