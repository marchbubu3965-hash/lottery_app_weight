import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from app.services.participant_service import ParticipantService


class ParticipantsWindow:
    def __init__(self, parent):
        self.win = tk.Toplevel(parent)
        self.win.title("名單管理")
        self.win.geometry("850x520")
        self.win.resizable(False, False)

        self.service = ParticipantService()
        self.selected_id = None

        self._build_ui()
        self._load_data()

    def _build_ui(self):
        # ===== TreeView（支援多選）=====
        self.tree = ttk.Treeview(
            self.win,
            columns=("id", "name", "employee_no", "weight", "active"),
            show="headings",
            height=15,
            selectmode="extended"
        )

        for col, text, width in [
            ("id", "ID", 50),
            ("name", "姓名", 160),
            ("employee_no", "員工編號", 140),
            ("weight", "權重", 80),
            ("active", "啟用", 80),
        ]:
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="center")

        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        # ===== 表單 =====
        form = ttk.Frame(self.win)
        form.pack(pady=5)

        ttk.Label(form, text="姓名").grid(row=0, column=0)
        ttk.Label(form, text="員工編號").grid(row=0, column=2)
        ttk.Label(form, text="權重").grid(row=0, column=4)

        self.name_entry = ttk.Entry(form, width=15)
        self.emp_entry = ttk.Entry(form, width=15)
        self.weight_entry = ttk.Entry(form, width=8)

        self.name_entry.grid(row=0, column=1, padx=5)
        self.emp_entry.grid(row=0, column=3, padx=5)
        self.weight_entry.grid(row=0, column=5, padx=5)

        self.weight_entry.insert(0, "1")

        # ===== 按鈕 =====
        btn_frame = ttk.Frame(self.win)
        btn_frame.pack(pady=10)

        ttk.Button(btn_frame, text="新增", command=self.add).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="修改", command=self.update).grid(row=0, column=1, padx=5)
        ttk.Button(btn_frame, text="刪除（可多選）", command=self.delete).grid(row=0, column=2, padx=5)
        ttk.Button(btn_frame, text="切換啟用", command=self.toggle).grid(row=0, column=3, padx=5)
        ttk.Button(btn_frame, text="Excel 匯入", command=self.import_excel).grid(row=0, column=4, padx=5)

    def _load_data(self):
        self.selected_id = None
        self.tree.delete(*self.tree.get_children())

        for row in self.service.get_all_participants():
            self.tree.insert(
                "",
                "end",
                values=(
                    row["id"],
                    row["name"],
                    row["employee_no"],
                    row["weight"],
                    "是" if row["is_active"] else "否"
                )
            )

        self._clear_form()

    def _clear_form(self):
        self.name_entry.delete(0, tk.END)
        self.emp_entry.delete(0, tk.END)
        self.weight_entry.delete(0, tk.END)
        self.weight_entry.insert(0, "1")

    def on_select(self, event):
        selected = self.tree.selection()
        if not selected:
            self.selected_id = None
            return

        item = self.tree.item(selected[0])
        values = item.get("values")
        if not values:
            return

        self.selected_id = values[0]

        self.name_entry.delete(0, tk.END)
        self.name_entry.insert(0, values[1])

        self.emp_entry.delete(0, tk.END)
        self.emp_entry.insert(0, values[2] or "")

        self.weight_entry.delete(0, tk.END)
        self.weight_entry.insert(0, values[3])

    def _get_weight(self) -> int:
        try:
            weight = int(self.weight_entry.get())
            return max(weight, 1)
        except ValueError:
            return 1

    def add(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("錯誤", "姓名不可空白")
            return

        self.service.add(
            name=name,
            employee_no=self.emp_entry.get().strip() or None,
            weight=self._get_weight()
        )
        self._load_data()

    def update(self):
        if not self.selected_id:
            messagebox.showwarning("提示", "請先選擇一筆資料")
            return

        self.service.update(
            pid=self.selected_id,
            name=self.name_entry.get().strip(),
            employee_no=self.emp_entry.get().strip() or None,
            weight=self._get_weight()
        )
        self._load_data()

    def delete(self):
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showwarning("提示", "請至少選擇一筆資料")
            return

        ids = [self.tree.item(i, "values")[0] for i in selected_items]

        if not messagebox.askyesno(
            "確認刪除",
            f"確定刪除 {len(ids)} 筆名單？"
        ):
            return

        for pid in ids:
            self.service.delete(pid)

        self._load_data()

    def toggle(self):
        if not self.selected_id:
            messagebox.showwarning("提示", "請先選擇一筆資料")
            return

        item = self.tree.item(self.tree.selection()[0])
        active = item["values"][4] == "是"

        self.service.set_active(self.selected_id, not active)
        self._load_data()

    def import_excel(self):
        path = filedialog.askopenfilename(
            filetypes=[("Excel Files", "*.xlsx")]
        )
        if not path:
            return

        count = self.service.import_from_excel(path)
        messagebox.showinfo("完成", f"成功匯入 {count} 筆")
        self._load_data()
