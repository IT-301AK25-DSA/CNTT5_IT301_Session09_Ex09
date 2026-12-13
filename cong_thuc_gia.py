"""Tính giá khuyến mãi theo công thức hậu tố của bộ phận marketing Tiki."""

import re


def money(amount):
    """Có sẵn. Số tiền có dấu chấm ngăn cách hàng nghìn, ví dụ 225000 thành "225.000"."""
    sign = "-" if amount < 0 else ""
    return sign + f"{abs(amount):,}".replace(",", ".")


OPS = "+-*/"

# Số nguyên, có thể có dấu "-" đứng liền trước; không nhận "1.5", "12a", "1_0".
_SO_NGUYEN = re.compile(r"-?[0-9]+$")


def evaluate(formula):
    """Giá trị số nguyên của công thức hậu tố; công thức sai báo ValueError với thông báo đúng đặc tả."""
    tokens = formula.split()
    if not tokens:
        raise ValueError("Công thức rỗng")

    stack = []
    for token in tokens:
        if token not in OPS:
            if not _SO_NGUYEN.match(token):
                raise ValueError(f"Ký hiệu không hợp lệ: {token}")
            stack.append(int(token))
            continue

        # Phép tính cần đúng hai số; thiếu là công thức chưa đủ toán hạng.
        if len(stack) < 2:
            raise ValueError(f"Thiếu số cho phép tính {token}")
        right = stack.pop()   # số lấy ra trước là số bên phải
        left = stack.pop()    # số lấy ra sau là số bên trái

        if token == "+":
            stack.append(left + right)
        elif token == "-":
            stack.append(left - right)
        elif token == "*":
            stack.append(left * right)
        else:
            if right == 0:
                raise ValueError("Chia cho 0")
            # // là chia lấy phần nguyên, làm tròn xuống (đúng với số âm).
            stack.append(left // right)

    # Hết công thức mà không còn đúng một số: thừa số hoặc chưa hoàn chỉnh.
    if len(stack) != 1:
        raise ValueError("Thừa số, công thức chưa hoàn chỉnh")
    return stack[0]


def price_message(formula):
    """Dòng hiển thị cho người duyệt khuyến mãi."""
    try:
        return f"Giá: {money(evaluate(formula))}đ"
    except ValueError as loi:
        return f"Lỗi công thức: {loi}"


if __name__ == "__main__":
    for formula in ("120000 2 * 15000 -", "500000 500000 10 * 100 / -", "  99000   ",
                    "120000 * 2", "120000 2 3 *", "100000 0 /", "120000 2 x", "", "5000 8000 -"):
        print(f"{formula!r:32} -> {price_message(formula)}")
