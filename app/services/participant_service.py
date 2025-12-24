import sqlite3
from typing import List, Tuple

from app.db.database import get_connection


class ParticipantService:
    """
    名單管理服務：
    - CRUD（含 weight）
    - Excel 匯入
    - 抽籤狀態控制
    """

    # =========================
    # 新增
    # =========================
    def add(self, name: str, employee_no: str | None = None, weight: int = 1):
        if weight < 1:
            weight = 1

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            INSERT INTO participants (name, employee_no, weight)
            VALUES (?, ?, ?)
        """, (name, employee_no, weight))

        conn.commit()
        conn.close()

    # =========================
    # 更新
    # =========================
    def update(self, pid: int, name: str, employee_no: str | None, weight: int):
        if weight < 1:
            weight = 1

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE participants
            SET name = ?, employee_no = ?, weight = ?
            WHERE id = ?
        """, (name, employee_no, weight, pid))

        conn.commit()
        conn.close()

    # =========================
    # 刪除
    # =========================
    def delete(self, pid: int):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            DELETE FROM participants
            WHERE id = ?
        """, (pid,))

        conn.commit()
        conn.close()

    # =========================
    # 查詢
    # =========================
    def get_all_participants(self):
        conn = get_connection()
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cur.execute("""
            SELECT
                id,
                name,
                employee_no,
                weight,
                is_active,
                created_at
            FROM participants
            ORDER BY id
        """)

        rows = cur.fetchall()
        conn.close()
        return rows

    # =========================
    # 狀態控制
    # =========================
    def set_active(self, participant_id: int, active: bool):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            UPDATE participants
            SET is_active = ?
            WHERE id = ?
        """, (1 if active else 0, participant_id))

        conn.commit()
        conn.close()

    # =========================
    # 抽籤相關（含 weight）
    # =========================
    def get_active_participants(self) -> List[Tuple]:
        """
        回傳：[(id, name, weight)]
        """
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT id, name, weight
            FROM participants
            WHERE is_active = 1
        """)

        rows = cursor.fetchall()
        conn.close()
        return rows

    def mark_as_selected(self, participant_id: int) -> None:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE participants
            SET is_active = 0
            WHERE id = ?
        """, (participant_id,))

        conn.commit()
        conn.close()

    def reset_all_participants(self) -> None:
        """
        特別獎用：全部名單重設為可抽
        """
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE participants
            SET is_active = 1
        """)

        conn.commit()
        conn.close()

    # =========================
    # Excel 匯入（含 weight）
    # =========================
    def import_from_excel(self, file_path: str) -> int:
        """
        Excel 欄位：
        | name | employee_no | weight |
        """
        try:
            import openpyxl
        except ImportError:
            raise ImportError("請先安裝 openpyxl")

        workbook = openpyxl.load_workbook(file_path)
        sheet = workbook.active

        conn = get_connection()
        cursor = conn.cursor()

        count = 0

        # Header
        headers = [cell.value for cell in next(sheet.iter_rows(min_row=1, max_row=1))]
        header_map = {h: i for i, h in enumerate(headers) if h}

        if "name" not in header_map:
            raise ValueError("Excel 必須包含 name 欄位")

        for row in sheet.iter_rows(min_row=2, values_only=True):
            name = row[header_map["name"]]
            employee_no = row[header_map.get("employee_no")]
            weight = row[header_map.get("weight")] if "weight" in header_map else 1

            if not name:
                continue

            try:
                weight = int(weight)
            except (TypeError, ValueError):
                weight = 1

            if weight < 1:
                weight = 1

            cursor.execute("""
                INSERT INTO participants (name, employee_no, weight)
                VALUES (?, ?, ?)
            """, (
                str(name).strip(),
                str(employee_no).strip() if employee_no else None,
                weight
            ))

            count += 1

        conn.commit()
        conn.close()
        return count
# import sqlite3
# from typing import List, Tuple

# from app.db.database import get_connection


# class ParticipantService:
#     """
#     名單管理服務：
#     - CRUD
#     - Excel 匯入
#     - 抽籤狀態控制
#     """

#     # =========================
#     # 新增
#     # =========================
#     def add(self, name, employee_no=None):
#         conn = get_connection()
#         cur = conn.cursor()

#         cur.execute("""
#             INSERT INTO participants (name, employee_no)
#             VALUES (?, ?)
#         """, (name, employee_no))

#         conn.commit()
#         conn.close()

#     # =========================
#     # 更新
#     # =========================
#     def update(self, pid, name, employee_no):
#         conn = get_connection()
#         cur = conn.cursor()

#         cur.execute("""
#             UPDATE participants
#             SET name = ?, employee_no = ?
#             WHERE id = ?
#         """, (name, employee_no, pid))

#         conn.commit()
#         conn.close()

#     # =========================
#     # 刪除
#     # =========================
#     def delete(self, pid):
#         conn = get_connection()
#         cur = conn.cursor()

#         cur.execute("""
#             DELETE FROM participants
#             WHERE id = ?
#         """, (pid,))

#         conn.commit()
#         conn.close()

#     def get_all_participants(self):
#         conn = get_connection()
#         conn.row_factory = sqlite3.Row
#         cur = conn.cursor()

#         cur.execute("""
#             SELECT
#                 id,
#                 name,
#                 employee_no,
#                 is_active,
#                 created_at
#             FROM participants
#             ORDER BY id
#         """)

#         rows = cur.fetchall()
#         conn.close()
#         return rows

#     def set_active(self, participant_id: int, active: bool):
#         conn = get_connection()
#         cur = conn.cursor()

#         cur.execute("""
#             UPDATE participants
#             SET is_active = ?
#             WHERE id = ?
#         """, (1 if active else 0, participant_id))

#         conn.commit()
#         conn.close()

#     # =========================
#     # 抽籤相關
#     # =========================
#     def get_active_participants(self) -> List[Tuple]:
#         conn = get_connection()
#         cursor = conn.cursor()

#         cursor.execute(
#             "SELECT id, name FROM participants WHERE is_active = 1"
#         )
#         rows = cursor.fetchall()

#         conn.close()
#         return rows

#     def mark_as_selected(self, participant_id: int) -> None:
#         conn = get_connection()
#         cursor = conn.cursor()

#         cursor.execute(
#             "UPDATE participants SET is_active = 0 WHERE id = ?",
#             (participant_id,)
#         )

#         conn.commit()
#         conn.close()

#     def reset_all_participants(self) -> None:
#         """
#         特別獎用：全部名單重設為可抽
#         """
#         conn = get_connection()
#         cursor = conn.cursor()

#         cursor.execute(
#             "UPDATE participants SET is_active = 1"
#         )

#         conn.commit()
#         conn.close()

#     # =========================
#     # Excel 匯入
#     # =========================
#     def import_from_excel(self, file_path: str) -> int:
    
#     # 從 Excel 匯入 participants
#     # Excel 欄位：
#     # | name | employee_no |
    
#         try:
#             import openpyxl
#         except ImportError:
#             raise ImportError("請先安裝 openpyxl")

#         workbook = openpyxl.load_workbook(file_path)
#         sheet = workbook.active

#         conn = get_connection()
#         cursor = conn.cursor()

#         count = 0

#         # 讀取 header
#         headers = [cell.value for cell in next(sheet.iter_rows(min_row=1, max_row=1))]
#         header_map = {h: i for i, h in enumerate(headers) if h}

#         if "name" not in header_map:
#             raise ValueError("Excel 必須包含 name 欄位")

#         for row in sheet.iter_rows(min_row=2, values_only=True):
#             name = row[header_map["name"]]
#             employee_no = row[header_map.get("employee_no")]

#             if not name:
#                 continue

#             cursor.execute(
#                 """
#                 INSERT INTO participants (name, employee_no)
#                 VALUES (?, ?)
#                 """,
#                 (str(name).strip(), str(employee_no).strip() if employee_no else None)
#             )
#             count += 1

#         conn.commit()
#         conn.close()
#         return count

