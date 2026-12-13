# Phân tích và thiết kế: công thức giá hậu tố

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Lỗi / trả về trong các bẫy |
|---|---|---|---|
| `evaluate` | `str` — công thức hậu tố, các phần tử cách nhau bởi khoảng trắng; số là số nguyên, có thể có dấu `-` liền trước | `int` — giá trị công thức. Vd `"120000 2 * 15000 -"` → `225000`; `"5000 8000 -"` → `-3000` | Chuỗi rỗng/toàn khoảng trắng → `ValueError("Công thức rỗng")`. Phép tính khi ngăn xếp chưa đủ 2 số → `ValueError("Thiếu số cho phép tính <op>")`. Hết công thức mà ngăn xếp không còn đúng 1 số → `ValueError("Thừa số, công thức chưa hoàn chỉnh")`. Chia cho 0 → `ValueError("Chia cho 0")`. Phần tử không phải số nguyên và không phải `+ - * /` → `ValueError("Ký hiệu không hợp lệ: <token>")` |
| `price_message` | `str` — công thức hậu tố | `str` dạng `"Giá: 225.000đ"` (dùng `money`) | `str` dạng `"Lỗi công thức: <thông báo>"`, lấy nguyên văn thông báo của `evaluate` |

## 2. Chạy tay `500000 500000 10 * 100 / -`

Đọc trái sang phải; số thì `push`; phép tính thì `pop` số phải trước, số trái sau, tính rồi `push`.

| Phần tử | Ngăn xếp sau phần tử |
|---|---|
| `500000` | `[500000]` |
| `500000` | `[500000, 500000]` |
| `10` | `[500000, 500000, 10]` |
| `*` | `[500000, 5000000]` — pop `10`, pop `500000`, `500000 * 10` |
| `100` | `[500000, 5000000, 100]` |
| `/` | `[500000, 50000]` — pop `100`, pop `5000000`, `5000000 // 100` |
| `-` | `[450000]` — pop `50000`, pop `500000`, `500000 - 50000` |

Hết công thức, ngăn xếp còn đúng một số `450000` → kết quả `450000`, khớp `500000 − (500000 × 10 / 100)`.

## 3. Vị trí phát hiện từng loại lỗi

| Loại lỗi | Vị trí trong `evaluate` |
|---|---|
| Rỗng | Đầu hàm: `tokens = formula.split()` rồi `if not tokens: raise ValueError("Công thức rỗng")` — chặn trước khi đụng ngăn xếp, nên `""` và `"   "` đều bị bắt |
| Ký hiệu lạ | Khi đọc từng token: token không thuộc `OPS` và không khớp mẫu số nguyên `-?[0-9]+` → `raise ValueError("Ký hiệu không hợp lệ: " + token)` |
| Thiếu số | Ngay khi gặp phép tính: `if len(stack) < 2: raise ValueError("Thiếu số cho phép tính " + token)` — chưa `pop` gì nên không để lại trạng thái dở |
| Chia cho 0 | Trong nhánh `/`, **sau khi** `pop` hai số: `if right == 0: raise ValueError("Chia cho 0")` |
| Thừa số | Sau vòng lặp: `if len(stack) != 1: raise ValueError("Thừa số, công thức chưa hoàn chỉnh")` — bắt cả thừa số lẫn công thức dừng giữa chừng |

Thứ tự kiểm tra trong vòng lặp là: số → phép tính → lỗi ký hiệu, nên `"12a"`, `"1.5"`, `"^"`, `"1_0"` đều bị từ chối thay vì được `int()` cố chuyển.

## 4. Thứ tự hai số

Trong công thức hậu tố, toán hạng trái được `push` trước, toán hạng phải `push` sau nên nằm **trên đỉnh** ngăn xếp. Vì `pop` lấy từ đỉnh, số lấy ra **trước** là số **bên phải**:

```python
right = stack.pop()   # lấy trước → toán hạng phải
left = stack.pop()    # lấy sau  → toán hạng trái
stack.append(left - right)   # / cũng là left / right
```

Nếu nhầm thứ tự:

- `10 3 -` sẽ thành `3 - 10 = -7` thay vì `7` — sai dấu, và với phép trừ mọi kết quả đều bị đảo.
- `10 3 /` sẽ thành `3 // 10 = 0` thay vì `3` — sai hẳn giá trị.
- Phép trừ và chia **không giao hoán**, nên nhầm thứ tự là sai về bản chất chứ không chỉ lệch dấu; còn `+`, `*` giao hoán nên lỗi này bị che mất nếu chỉ thử cộng/nhân.

## 5. Chuyển `(120000 - 15000) * 2` sang hậu tố

Biểu thức trung tố `(120000 - 15000) * 2` chuyển thành hậu tố:

```plaintext
120000 15000 - 2 *
```

Kiểm tra bằng hàm: `evaluate("120000 15000 - 2 *")` → ngăn xếp `[120000, 15000]` → `-` cho `[105000]` → `2` cho `[105000, 2]` → `*` cho `[210000]` → kết quả `210000`, đúng `105000 × 2`. Chạy thật: `Giá: 210.000đ`.

## 6. Bộ dữ liệu thử

| Công thức | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---|---|---|
| `10 3 -` (bẫy 1) | `7` | `Giá: 7đ` ✓ |
| `10 3 /` (bẫy 1, làm tròn xuống) | `3` | `Giá: 3đ` ✓ |
| `   7   -2   * ` (bẫy 2: khoảng trắng + số âm) | `-14` | `Giá: -14đ` ✓ |
| `120000 * 2` (bẫy 3: thiếu số) | `Lỗi công thức: Thiếu số cho phép tính *` | `Lỗi công thức: Thiếu số cho phép tính *` ✓ |
| `120000 2 3 *` (bẫy 3: thừa số) | `Lỗi công thức: Thừa số, công thức chưa hoàn chỉnh` | `Lỗi công thức: Thừa số, công thức chưa hoàn chỉnh` ✓ |
| `100000 0 /` (bẫy 4: chia 0) | `Lỗi công thức: Chia cho 0` | `Lỗi công thức: Chia cho 0` ✓ |
| `2 3 ^` (bẫy 4: ký hiệu lạ) | `Lỗi công thức: Ký hiệu không hợp lệ: ^` | `Lỗi công thức: Ký hiệu không hợp lệ: ^` ✓ |
| `""` (rỗng) | `Lỗi công thức: Công thức rỗng` | `Lỗi công thức: Công thức rỗng` ✓ |
| `"1 " + "1 + " * 50000` (bẫy 5: 100.001 phần tử) | `50001` | `50001` ✓ |
| `5000 8000 -` (kết quả âm) | `-3000` → `Giá: -3.000đ` | `Giá: -3.000đ` ✓ |

## 7. Độ phức tạp

- **Thời gian: O(n)** với n là số phần tử công thức — mỗi phần tử được đọc một lần, mỗi số `push` một lần, mỗi phép tính `pop` 2 lần và `push` 1 lần, đều là O(1). `formula.split()` cũng O(n).
- **Bộ nhớ phụ: O(n)** — ngăn xếp. Trường hợp xấu nhất là công thức toàn số (không có phép tính), khi đó ngăn xếp cao tới **n** phần tử; công thức cân bằng thì độ cao bằng mức lồng tính toán, thường nhỏ.
- Vòng lặp thuần (không đệ quy) nên công thức 100.001 phần tử vẫn chạy, không lo giới hạn độ sâu đệ quy.

## Kết luận

- Cài đặt dùng ngăn xếp `list` với `append`/`pop`, không `eval`, không đệ quy; giữ nguyên tên hàm, tham số và nguyên văn 5 thông báo lỗi.
- Xử lý đủ 5 bẫy: thứ tự toán hạng (bẫy 1), khoảng trắng và số âm (bẫy 2), thiếu/thừa số (bẫy 3), chia 0 và ký hiệu lạ (bẫy 4), công thức dài (bẫy 5).
- `python cong_thuc_gia.py` in đúng 9 dòng như kịch bản; `pytest -q` xanh 8/8.
