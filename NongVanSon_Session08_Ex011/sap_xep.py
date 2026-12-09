"Chỉnh sửa thứ tự danh sách phát bằng danh sách liên kết đơn."

class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class EditablePlaylist:
    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0
        self._codes = set()

    def _find_node(self, code):
        current = self.head
        while current is not None:
            if current.value.split(" - ", 1)[0] == code:
                return current
            current = current.next
        return None

    def add_song(self, code, title):
        code = code.strip().upper()
        title = title.strip()

        if code in self._codes:
            return f"Bài {code} đã có trong danh sách phát."

        new_node = Node(f"{code} - {title}")

        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node

        self._codes.add(code)
        self.size += 1
        return f"Đã thêm: {new_node.value}"

    def insert_after(self, after_code, code, title):
        after_code = after_code.strip().upper()
        code = code.strip().upper()
        title = title.strip()

        if code in self._codes:
            return f"Bài {code} đã có trong danh sách phát."

        marker = self._find_node(after_code)
        if marker is None:
            return f"Không tìm thấy bài {after_code} để chèn sau."

        new_node = Node(f"{code} - {title}")
        # Giữ phần danh sách phía sau trước khi nối node mới vào node mốc.
        new_node.next = marker.next
        marker.next = new_node

        if marker is self.tail:
            self.tail = new_node

        self._codes.add(code)
        self.size += 1
        return f"Đã chèn: {new_node.value} (sau {after_code})"

    def move_to_top(self, code):
        code = code.strip().upper()

        previous = None
        current = self.head
        while current is not None and current.value.split(" - ", 1)[0] != code:
            previous = current
            current = current.next

        if current is None:
            return f"Không tìm thấy bài {code} trong danh sách phát."

        if current is self.head:
            return f"Bài {code} đã ở đầu danh sách phát."

        # Gỡ node hiện tại khỏi vị trí cũ bằng liên kết của node đứng trước.
        previous.next = current.next
        if current is self.tail:
            self.tail = previous

        # Nối chính node vừa gỡ vào đầu, không tạo node mới.
        current.next = self.head
        self.head = current
        return f"Đã đưa lên đầu: {current.value}"

    def to_lines(self):
        if self.head is None:
            return ["Danh sách phát đang trống."]

        lines = []
        current = self.head
        number = 1
        while current is not None:
            lines.append(f"{number}. {current.value}")
            number += 1
            current = current.next
        return lines


if __name__ == "__main__":
    playlist = EditablePlaylist()
    print(playlist.add_song("ZM001", "Bình minh trên phố"))
    print(playlist.add_song("  zm002 ", " Mưa đêm "))
    print(playlist.add_song("ZM003", "Đường về nhà"))
    print(playlist.insert_after("zm001", "ZM004", "Phố cũ"))
    print(playlist.insert_after("ZM999", "ZM005", "Gió qua thềm"))
    print(playlist.insert_after("ZM002", "zm004", "Phố cũ"))
    print(playlist.insert_after("ZM003", "ZM005", "Gió qua thềm"))
    print(playlist.add_song("ZM006", "Ngày nắng"))
    for line in playlist.to_lines():
        print(line)
    print(playlist.move_to_top("ZM001"))
    print(playlist.move_to_top("ZM999"))
    print(playlist.move_to_top("zm006"))
    print(playlist.add_song("ZM007", "Đêm thành phố"))
    for line in playlist.to_lines():
        print(line)
    print("Số bài:", playlist.size, "| bài cuối:", playlist.tail.value)
