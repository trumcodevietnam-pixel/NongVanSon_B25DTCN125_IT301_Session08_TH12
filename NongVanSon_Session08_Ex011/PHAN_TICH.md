# Phân tích và thiết kế: sắp xếp lại danh sách phát

## 1. Input / Output

Quy ước: `code` và `after_code` là chuỗi; trước khi xử lý đều dùng `strip().upper()`. `title` là chuỗi và dùng `strip()`. Mỗi node lưu một chuỗi theo dạng `MÃ_BÀI - TÊN_BÀI`.

| Chức năng | Đầu vào | Trường hợp thường | Trường hợp đặc biệt / bẫy |
|---|---|---|---|
| `add_song(code, title)` | Hai chuỗi: mã bài và tên bài | Thêm node cuối, trả `Đã thêm: ZM001 - Bình minh trên phố`. | Mã đã tồn tại: không đổi danh sách, trả `Bài ZM001 đã có trong danh sách phát.` |
| `insert_after(after_code, code, title)` | Ba chuỗi: mã bài mốc, mã bài mới, tên bài mới | Chèn ngay sau node mốc, trả `Đã chèn: ZM004 - Phố cũ (sau ZM001)`. | Mã mới bị trùng: kiểm tra trước cả việc tìm mốc và trả thông báo trùng. Không tìm thấy mốc (kể cả danh sách rỗng): trả `Không tìm thấy bài ZM999 để chèn sau.` và không đổi danh sách. Chèn sau `tail`: cập nhật `tail` thành node mới. |
| `move_to_top(code)` | Một chuỗi: mã bài cần chuyển | Gỡ node tìm được rồi nối chính node đó vào đầu, trả `Đã đưa lên đầu: ZM002 - Mưa đêm`. | Node đã ở đầu (kể cả danh sách một node): trả `Bài ZM001 đã ở đầu danh sách phát.`. Không tìm thấy mã hoặc danh sách rỗng: trả `Không tìm thấy bài ZM999 trong danh sách phát.`. Nếu node cần chuyển ở cuối, phải cập nhật `tail` về node đứng trước. `size` không đổi. |
| `to_lines()` | Không có tham số | Trả list chuỗi đã đánh số từ `1.`, theo đúng thứ tự liên kết. | Danh sách rỗng: trả `["Danh sách phát đang trống."]`. |

Lớp dùng thêm `_codes` (set mã bài) để kiểm tra mã trùng trung bình O(1), nhưng thứ tự danh sách vẫn chỉ được lưu bằng các node liên kết; không dùng list Python để lưu playlist.

## 2. Giải pháp sửa liên kết

### 2.1. `insert_after`: gán liên kết theo đúng thứ tự

Giả sử `marker` là node mốc, `new_node` là node mới và `B` là phần còn lại của danh sách.

**Thứ tự đúng:**

1. `new_node.next = marker.next` — cho node mới trỏ tới phần còn lại `B`.
2. `marker.next = new_node` — cho node mốc trỏ tới node mới.

Trước khi chèn:

```text
marker ──next──> B ──next──> ...
```

Sau khi gán đúng:

```text
marker ──next──> new_node ──next──> B ──next──> ...
```

**Nếu gán ngược thứ tự:**

```python
marker.next = new_node
new_node.next = marker.next
```

Ngay sau dòng đầu, `marker.next` đã là `new_node`. Dòng thứ hai vì vậy làm `new_node.next` trỏ lại chính `new_node`:

```text
marker ──next──> new_node
                    ↑   │
                    └───┘  (vòng lặp, phần B bị mất khỏi đường đi)
```

Do đó phải lưu liên kết cũ vào `new_node.next` trước, rồi mới thay `marker.next`. Nếu `marker` chính là `tail`, sau khi chèn phải gán `tail = new_node`. Mỗi lần chèn thành công tăng `size` đúng một.

### 2.2. `move_to_top`: node cần giữ khi duyệt

Khi duyệt danh sách liên kết đơn, cần giữ hai tham chiếu:

- `current`: node đang kiểm tra, cũng là node cần chuyển nếu tìm thấy.
- `previous`: node đứng ngay trước `current`, dùng để nối tắt node bị gỡ.

**Trường hợp node cần chuyển nằm giữa:**

Trước:

```text
head → A → previous → current → C → ... → tail
```

Sửa `previous.next = current.next` để gỡ `current`, sau đó `current.next = head` và `head = current`:

```text
head → current → A → previous → C → ... → tail
```

`tail` không đổi và `size` không đổi.

**Trường hợp node cần chuyển nằm cuối:**

Trước:

```text
head → A → previous → current(tail) → None
```

Gỡ node cuối bằng `previous.next = current.next` (lúc này `current.next` là `None`), đồng thời cập nhật `tail = previous`. Sau đó nối node cũ vào đầu:

```text
head → current → A → previous(tail) → None
```

Nếu không cập nhật `tail`, `tail` vẫn trỏ tới node đã chuyển lên đầu. Lần `add_song` tiếp theo có thể nối sai vị trí và làm mất phần danh sách còn lại.

Nếu `current is head`, không cần sửa liên kết; trả thông báo bài đã ở đầu. Nếu không tìm thấy `current`, không thay đổi cấu trúc.

## 3. Mã giả

### `insert_after(after_code, code, title)`

```text
Chuẩn hóa after_code, code và title
Nếu code đã có trong tập mã:
    trả thông báo bài bị trùng
Duyệt từ head để tìm node có mã after_code
Nếu không tìm thấy:
    trả thông báo không tìm thấy bài mốc
Tạo new_node
new_node.next = node_mốc.next
node_mốc.next = new_node
Nếu node_mốc là tail:
    tail = new_node
Thêm code vào tập mã và tăng size
Trả thông báo đã chèn
```

### `move_to_top(code)`

```text
Chuẩn hóa code
previous = None, current = head
Duyệt đến khi current có mã code hoặc current là None:
    previous = current
    current = current.next
Nếu current là None:
    trả thông báo không tìm thấy
Nếu current là head:
    trả thông báo đã ở đầu
previous.next = current.next
Nếu current là tail:
    tail = previous
current.next = head
head = current
Trả thông báo đã đưa lên đầu
```

## 4. Chi phí Big-O (n là số bài)

| Chức năng | Big-O thời gian | Lý do |
|---|---:|---|
| `add_song` | O(1) trung bình | Kiểm tra trùng bằng set O(1) trung bình; nối node qua `tail` và cập nhật `tail`, `size` đều O(1). |
| `insert_after` | O(n) | Kiểm tra trùng bằng set O(1), nhưng tìm node mốc phải duyệt tối đa n node. Các phép sửa liên kết sau khi tìm thấy là O(1). |
| `move_to_top` | O(n) | Tìm node và node đứng trước cần tối đa n bước; gỡ node và nối lên đầu chỉ O(1). |
| `to_lines` | O(n) | Phải duyệt tất cả n node để tạo các dòng kết quả. |

Riêng `move_to_top`: phần tìm kiếm là O(n); phần gỡ node và nối node lên đầu là O(1). Tổng thể vẫn là O(n) vì bước tìm kiếm chi phối.

So với list Python, chèn/xóa ở đầu hoặc giữa list thường phải dịch chuyển các phần tử nên tốn O(n). Với danh sách liên kết đơn, khi đã có tham chiếu đến node cần sửa và node đứng trước, thao tác gỡ/nối chỉ sửa một vài con trỏ, tốn O(1). Tuy nhiên, tìm node theo mã trong danh sách liên kết đơn vẫn tốn O(n). `add_song` đạt O(1) trung bình nhờ `tail` và tập `_codes` hỗ trợ kiểm tra trùng.
