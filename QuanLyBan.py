

CAM, CAM_DAM, VANG = "#E8452C", "#C93A22", "#F5A623"
BG, WHITE, GREY, TEXT, MUTED = "#FAF7F5", "#FFFFFF", "#D9D4D0", "#2B2522", "#7A716C"
FONT = "Segoe UI"  # đổi thành "Be Vietnam Pro" nếu máy đã cài font này
KV = ["Tầng 1", "Tầng 2", "Ngoài trời"]
STATUS = {
    "trong": dict(ten="Trống", bg="#E6F6EA", bd="#3FA45B"),
    "co_khach": dict(ten="Có khách", bg="#FBD9D0", bd=CAM_DAM),
    "cho_thanh_toan": dict(ten="Chờ thanh toán", bg="#FFF0CF", bd=VANG),
    "da_dat": dict(ten="Đã đặt", bg="#DCEBFB", bd="#3B82D6"),
}
RES_ST = {  # tên, nền, chữ
    "cho": ("Chờ", "#FFF0CF", "#8A5A00"),
    "da_den": ("Đã đến", "#E6F6EA", "#1E7A3A"),
    "huy": ("Hủy", "#ECEAE8", "#6B6560"),
}
CW, CH, GRID = 140, 104, 10      # kích thước thẻ bàn, bước hít lưới
OPEN_H, CLOSE_H, RES_MIN = 10, 22, 90


def money(n):
    return f"{n:,}".replace(",", ".") + "đ"


def mins(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Seouly - Quản lý bàn")
        self.geometry("1320x780")
        self.minsize(1100, 650)
        self.configure(bg=BG)
        self.kv, self.edit, self.sel, self.drag = KV[0], False, None, None
        self.blink, self.ticks, self.snap = False, 0, None
        self.res_view = "list"
        self.init_data()
        self.styles()
        self.build_layout()
        self.refresh_all()
        self.tick()

    # ------------------------------------------------------------------ dữ liệu mẫu
    def init_data(self):
        now = datetime.now()
        self.tables = {}

        def add(i, so, kv, cho, col, row, tt="trong", m=None, mon=None):
            self.tables[i] = dict(
                id=i, so=so, kv=kv, cho=cho, x=20 + col * (CW + 30), y=20 + row * (CH + 30),
                tt=tt, gio_mo=now - timedelta(minutes=m) if m is not None else None,
                mon=mon or [], gop=[], khach=0)

        add(1, "B01", KV[0], 2, 0, 0)
        add(2, "B02", KV[0], 2, 1, 0, "co_khach", 42, [["Mỳ cay hải sản", 2, 49000], ["Trà đào cam sả", 2, 25000]])
        add(3, "B03", KV[0], 4, 2, 0, "co_khach", 95, [["Mỳ cay bò", 3, 45000], ["Kim chi", 1, 15000], ["Coca", 3, 15000]])
        add(4, "B04", KV[0], 4, 3, 0, "cho_thanh_toan", 70, [["Mỳ cay hải sản", 4, 49000], ["Tokbokki", 1, 35000]])
        add(5, "B05", KV[0], 4, 0, 1)
        add(6, "B06", KV[0], 6, 1, 1)
        add(7, "B07", KV[0], 6, 2, 1, "co_khach", 15, [["Mỳ cay bò", 2, 45000]])
        add(8, "B08", KV[0], 8, 3, 1)
        add(9, "B09", KV[1], 4, 0, 0)
        add(10, "B10", KV[1], 4, 1, 0, "co_khach", 28, [["Combo mỳ + trà", 2, 65000]])
        add(11, "B11", KV[1], 6, 2, 0)
        add(12, "B12", KV[1], 8, 0, 1)
        add(13, "N01", KV[2], 4, 0, 0)
        add(14, "N02", KV[2], 4, 1, 0)
        d = date.today()
        soon = now + timedelta(minutes=40)
        self.res = [
            dict(id=1, ten="Nguyễn Thị Lan", sdt="0905123456", n=6, ngay=d, gio="18:30", ban=8, ghi="Cần ghế trẻ em", tt="cho", ly_do=""),
            dict(id=2, ten="Trần Minh", sdt="0912345678", n=2, ngay=d, gio=f"{soon.hour:02d}:{soon.minute // 15 * 15:02d}", ban=1, ghi="", tt="cho", ly_do=""),
            dict(id=3, ten="Lê Hoa", sdt="0987654321", n=4, ngay=d, gio="12:00", ban=None, ghi="Sinh nhật", tt="cho", ly_do=""),
            dict(id=4, ten="Phạm Quân", sdt="0933111222", n=3, ngay=d, gio="19:00", ban=6, ghi="", tt="huy", ly_do=""),
        ]

    # ------------------------------------------------------------------ giao diện chung
    def styles(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("TNotebook", background=BG, borderwidth=0)
        s.configure("TNotebook.Tab", font=(FONT, 11, "bold"), padding=(18, 8), background=BG, foreground=MUTED)
        s.map("TNotebook.Tab", foreground=[("selected", CAM_DAM)], background=[("selected", WHITE)])
        s.configure("Treeview", rowheight=32, font=(FONT, 10), background=WHITE, fieldbackground=WHITE)
        s.configure("Treeview.Heading", font=(FONT, 10, "bold"), background="#F1ECE9")

    def btn(self, parent, text, cmd, primary=False, **kw):
        if primary:
            return tk.Button(parent, text=text, command=cmd, bg=CAM_DAM, fg="white", activebackground=CAM,
                             activeforeground="white", relief="flat", font=(FONT, 10, "bold"), padx=14, pady=6,
                             cursor="hand2", **kw)
        return tk.Button(parent, text=text, command=cmd, bg=WHITE, fg=TEXT, activebackground="#F1ECE9",
                         relief="solid", bd=1, font=(FONT, 10), padx=12, pady=5, cursor="hand2", **kw)

    def toast(self, msg):
        lb = tk.Label(self, text=msg, bg="#2B2522", fg="white", font=(FONT, 10), padx=16, pady=9)
        lb.place(relx=1, rely=1, x=-20, y=-20, anchor="se")
        self.after(2500, lb.destroy)

    def dlg(self, title):
        d = tk.Toplevel(self)
        d.title(title)
        d.configure(bg=WHITE, padx=20, pady=16)
        d.transient(self)
        d.grab_set()
        d.resizable(False, False)
        return d

    def build_layout(self):
        head = tk.Frame(self, bg=WHITE, height=56)
        head.pack(fill="x")
        tk.Label(head, text="Quản lý bàn", bg=WHITE, fg=TEXT, font=(FONT, 16, "bold")).pack(side="left", padx=24, pady=12)
        tk.Label(head, text="👤 Quản lý ▾", bg=WHITE, fg=TEXT, font=(FONT, 10)).pack(side="right", padx=24)
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)
        side = tk.Frame(body, bg=WHITE, width=200)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        tk.Label(side, text="🍜 Seouly", bg=WHITE, fg=CAM_DAM, font=(FONT, 15, "bold")).pack(pady=(18, 14))
        for name in ["Tổng quan", "Bán hàng (POS)", "Thực đơn", "Quản lý bàn", "Kho", "Báo cáo"]:
            on = name == "Quản lý bàn"
            tk.Label(side, text=name, anchor="w", padx=22, pady=10, bg="#FDE3DD" if on else WHITE,
                     fg=CAM_DAM if on else TEXT, font=(FONT, 11, "bold" if on else "normal")).pack(fill="x")
        main = tk.Frame(body, bg=BG)
        main.pack(side="left", fill="both", expand=True, padx=14, pady=8)
        nb = ttk.Notebook(main)
        nb.pack(fill="both", expand=True)
        self.tab_map, self.tab_res = tk.Frame(nb, bg=BG), tk.Frame(nb, bg=BG)
        nb.add(self.tab_map, text="Sơ đồ bàn")
        nb.add(self.tab_res, text="Đặt bàn")
        self.build_map_tab()
        self.build_res_tab()

    def refresh_all(self):
        self.sync_reserved()
        self.redraw_map()
        self.show_panel()
        self.refresh_res()

    # ------------------------------------------------------------------ tab Sơ đồ bàn
    def build_map_tab(self):
        self.tb = tk.Frame(self.tab_map, bg=BG)
        self.tb.pack(fill="x", pady=10)
        self.kv_btns = {}
        seg = tk.Frame(self.tb, bg=BG)
        seg.pack(side="left")
        for k in KV:
            b = tk.Button(seg, text=k, relief="solid", bd=1, font=(FONT, 10, "bold"), padx=14, pady=5,
                          command=lambda k=k: self.set_kv(k), cursor="hand2")
            b.pack(side="left")
            self.kv_btns[k] = b
        self.legend = tk.Frame(self.tb, bg=BG)
        self.legend.pack(side="left", padx=20)
        self.tb_right = tk.Frame(self.tb, bg=BG)
        self.tb_right.pack(side="right")
        self.build_tb_right()
        wrap = tk.Frame(self.tab_map, bg=BG)
        wrap.pack(fill="both", expand=True)
        wrap.columnconfigure(0, weight=1)
        wrap.rowconfigure(0, weight=1)
        self.cv = tk.Canvas(wrap, bg="#FFFDFB", highlightthickness=1, highlightbackground=GREY)
        self.cv.grid(row=0, column=0, sticky="nsew")
        self.panel = tk.Frame(wrap, bg=WHITE, width=300, highlightthickness=1, highlightbackground=GREY)
        self.panel.grid(row=0, column=1, sticky="ns", padx=(10, 0))
        self.panel.grid_propagate(False)
        self.panel.grid_remove()
        self.cv.bind("<ButtonPress-1>", self.on_press)
        self.cv.bind("<B1-Motion>", self.on_motion)
        self.cv.bind("<ButtonRelease-1>", self.on_release)

    def build_tb_right(self):
        for w in self.tb_right.winfo_children():
            w.destroy()
        if self.edit:
            self.btn(self.tb_right, "+ Thêm bàn", self.dlg_them_ban).pack(side="left", padx=4)
            self.btn(self.tb_right, "Hủy", self.huy_chinh).pack(side="left", padx=4)
            self.btn(self.tb_right, "Lưu sơ đồ", self.luu_chinh, primary=True).pack(side="left", padx=4)
        else:
            self.btn(self.tb_right, "Chỉnh sơ đồ", self.bat_chinh).pack(side="left", padx=4)
            self.btn(self.tb_right, "+ Mở bàn", lambda: self.dlg_mo_ban(), primary=True).pack(side="left", padx=4)

    def set_kv(self, k):
        self.kv, self.sel = k, None
        self.refresh_all()

    def kv_tables(self):
        return [t for t in self.tables.values() if t["kv"] == self.kv]

    def redraw_map(self):
        for k, b in self.kv_btns.items():
            b.config(bg=CAM_DAM if k == self.kv else WHITE, fg="white" if k == self.kv else TEXT)
        for w in self.legend.winfo_children():
            w.destroy()
        for key, st in STATUS.items():
            n = sum(1 for t in self.kv_tables() if t["tt"] == key)
            tk.Label(self.legend, text="●", fg=st["bd"], bg=BG, font=(FONT, 12)).pack(side="left")
            tk.Label(self.legend, text=f"{st['ten']} {n}", bg=BG, fg=TEXT, font=(FONT, 9)).pack(side="left", padx=(0, 10))
        c = self.cv
        c.delete("all")
        for gx in range(0, 2000, 50):
            c.create_line(gx, 0, gx, 1200, fill="#F3EFEC")
        for gy in range(0, 1200, 50):
            c.create_line(0, gy, 2000, gy, fill="#F3EFEC")
        ts = self.kv_tables()
        if not ts:
            c.create_text(300, 160, text="Khu vực này chưa có bàn", font=(FONT, 14), fill=MUTED)
            b = self.btn(c, "Thêm bàn đầu tiên", self.bat_chinh, primary=True)
            c.create_window(300, 210, window=b)
        for t in ts:
            self.draw_card(t)

    def draw_card(self, t):
        c, x, y, st = self.cv, t["x"], t["y"], STATUS[t["tt"]]
        tag, now = f"t{t['id']}", datetime.now()
        soon = False
        info = []
        if t["tt"] in ("co_khach", "cho_thanh_toan") and t["gio_mo"]:
            m = int((now - t["gio_mo"]).total_seconds() // 60)
            info.append((f"⏱ {m} phút", CAM_DAM if m > 90 else TEXT, "normal"))
            info.append((money(sum(s * g for _, s, g in t["mon"])), TEXT, "bold"))
        elif t["tt"] == "da_dat":
            r = self.next_res(t["id"])
            if r:
                info.append((f"{r['gio']} · {r['ten'].split()[-1]}", TEXT, "bold"))
                soon = (self.res_dt(r) - now).total_seconds() / 60 <= 30
        kw = dict(fill=st["bg"], outline=st["bd"], width=4 if self.sel == t["id"] else 2, tags=(tag,))
        if self.edit:
            kw["dash"] = (5, 3)
        c.create_rectangle(x, y, x + CW, y + CH, **kw)
        if soon:
            c.create_rectangle(x, y, x + CW, y + CH, outline=VANG, width=4, fill="", tags=(tag, "warn"))
        c.create_text(x + 10, y + 8, anchor="nw", text=t["so"], font=(FONT, 15, "bold"), fill=TEXT, tags=(tag,))
        c.create_text(x + CW - 10, y + 12, anchor="ne", text=f"👤 {t['cho']} chỗ", font=(FONT, 9), fill=MUTED, tags=(tag,))
        label = st["ten"] + (" · Gộp " + "+".join(t["gop"]) if t["gop"] else "")
        c.create_text(x + 10, y + CH - 8, anchor="sw", text=("✥ " if self.edit else "") + label,
                      font=(FONT, 8, "bold"), fill=st["bd"], tags=(tag,))
        for i, (txt, col, wt) in enumerate(info):
            c.create_text(x + 10, y + 40 + i * 20, anchor="nw", text=txt, font=(FONT, 10, wt), fill=col, tags=(tag,))

    # ------------------------------------------------------------------ kéo-thả
    def table_at(self, x, y, skip=None):
        for t in self.kv_tables():
            if t["id"] != skip and t["x"] <= x <= t["x"] + CW and t["y"] <= y <= t["y"] + CH:
                return t
        return None

    def on_press(self, e):
        t = self.table_at(e.x, e.y)
        if not t:
            self.drag = None
            return
        can = self.edit or t["tt"] == "co_khach"
        self.drag = dict(id=t["id"], x0=e.x, y0=e.y, px=e.x, py=e.y, moved=False, can=can)

    def on_motion(self, e):
        d = self.drag
        if not d or not d["can"]:
            return
        if not d["moved"] and abs(e.x - d["x0"]) + abs(e.y - d["y0"]) < 6:
            return
        d["moved"] = True
        self.cv.tag_raise(f"t{d['id']}")
        self.cv.move(f"t{d['id']}", e.x - d["px"], e.y - d["py"])
        d["px"], d["py"] = e.x, e.y

    def on_release(self, e):
        d, self.drag = self.drag, None
        if not d:
            return
        t = self.tables[d["id"]]
        if not d["moved"]:
            self.sel = t["id"]
            self.redraw_map()
            self.show_panel()
            return
        if self.edit:
            t["x"] = max(0, round((t["x"] + e.x - d["x0"]) / GRID) * GRID)
            t["y"] = max(0, round((t["y"] + e.y - d["y0"]) / GRID) * GRID)
            self.redraw_map()
            return
        dst = self.table_at(e.x, e.y, skip=t["id"])
        self.redraw_map()
        if dst and dst["tt"] == "trong":
            self.chuyen_ban(t, dst)
        elif dst and dst["tt"] == "co_khach":
            self.gop_ban(dst, [t])

    # ------------------------------------------------------------------ ngăn chi tiết
    def show_panel(self):
        for w in self.panel.winfo_children():
            w.destroy()
        t = self.tables.get(self.sel)
        if not t or t["kv"] != self.kv:
            self.panel.grid_remove()
            return
        self.panel.grid()
        p, st = self.panel, STATUS[t["tt"]]
        top = tk.Frame(p, bg=WHITE)
        top.pack(fill="x", padx=14, pady=(14, 4))
        tk.Label(top, text=f"Bàn {t['so']} · {t['kv']}", bg=WHITE, font=(FONT, 13, "bold")).pack(side="left")
        tk.Button(top, text="Đóng ✕", relief="flat", bg=WHITE, command=self.dong_panel, cursor="hand2").pack(side="right")
        tk.Label(p, text=" " + st["ten"] + " ", bg=st["bg"], fg=st["bd"], font=(FONT, 9, "bold")).pack(anchor="w", padx=14)
        if self.edit:
            self.btn(p, "Sửa bàn", lambda: self.dlg_them_ban(t)).pack(fill="x", padx=14, pady=(16, 4))
            self.btn(p, "Xóa bàn", lambda: self.xoa_ban(t)).pack(fill="x", padx=14, pady=4)
            return
        info = f"{t['cho']} chỗ"
        if t["gio_mo"]:
            info += f" · mở lúc {t['gio_mo']:%H:%M} · {int((datetime.now() - t['gio_mo']).total_seconds() // 60)} phút"
        tk.Label(p, text=info, bg=WHITE, fg=MUTED, font=(FONT, 9)).pack(anchor="w", padx=14, pady=(8, 6))
        if t["tt"] in ("co_khach", "cho_thanh_toan"):
            box = tk.Frame(p, bg=WHITE)
            box.pack(fill="x", padx=14)
            if not t["mon"]:
                tk.Label(box, text="Chưa có món nào", bg=WHITE, fg=MUTED, font=(FONT, 9)).pack(anchor="w")
            for ten, sl, g in t["mon"]:
                row = tk.Frame(box, bg=WHITE)
                row.pack(fill="x", pady=1)
                tk.Label(row, text=f"{ten} × {sl}", bg=WHITE, font=(FONT, 10)).pack(side="left")
                tk.Label(row, text=money(sl * g), bg=WHITE, font=(FONT, 10)).pack(side="right")
            tk.Label(p, text="Tổng: " + money(sum(s * g for _, s, g in t["mon"])), bg=WHITE, fg=CAM_DAM,
                     font=(FONT, 13, "bold")).pack(anchor="e", padx=14, pady=8)
            self.btn(p, "Xem đơn / Thêm món", lambda: messagebox.showinfo("POS", "Sẽ chuyển sang màn Bán hàng (POS) với bàn này.")).pack(fill="x", padx=14, pady=3)
        acts = {
            "trong": [("Mở bàn", lambda: self.dlg_mo_ban(t["id"]), True), ("Đặt bàn", lambda: self.res_form(ban=t["id"]), False)],
            "co_khach": [("Thanh toán", lambda: self.thanh_toan(t), True), ("Chuyển bàn", lambda: self.dlg_chuyen(t), False),
                         ("Gộp bàn", lambda: self.dlg_gop(t), False), ("Tách bàn", lambda: self.dlg_tach(t), False)],
            "cho_thanh_toan": [("Thanh toán", lambda: self.thanh_toan(t), True), ("Chuyển bàn", lambda: self.dlg_chuyen(t), False)],
            "da_dat": [("Khách đã đến / Mở bàn", lambda: self.khach_den(self.next_res(t["id"])), True),
                       ("Hủy đặt", lambda: self.huy_dat(self.next_res(t["id"])), False),
                       ("Xem thông tin đặt", lambda: self.xem_dat(self.next_res(t["id"])), False)],
        }
        for text, cmd, prim in acts[t["tt"]]:
            self.btn(p, text, cmd, primary=prim).pack(fill="x", padx=14, pady=3)

    def dong_panel(self):
        self.sel = None
        self.redraw_map()
        self.show_panel()

    # ------------------------------------------------------------------ nghiệp vụ bàn
    def free_list(self):
        return sorted([t for t in self.tables.values() if t["tt"] == "trong"], key=lambda t: (KV.index(t["kv"]), t["so"]))

    @staticmethod
    def lbl(t):
        return f"{t['kv']} · {t['so']} ({t['cho']} chỗ)"

    def open_table(self, t, khach=0):
        t.update(tt="co_khach", gio_mo=datetime.now(), mon=[], gop=[], khach=khach)

    def dlg_mo_ban(self, tid=None):
        free = self.free_list()
        if not free:
            return messagebox.showinfo("Mở bàn", "Hiện không còn bàn trống")
        d = self.dlg("Mở bàn")
        labels = [self.lbl(t) for t in free]
        cb = ttk.Combobox(d, values=labels, state="readonly", width=30)
        cb.current(next((i for i, t in enumerate(free) if t["id"] == tid), 0))
        kh = tk.StringVar()
        tk.Label(d, text="Bàn", bg=WHITE).grid(row=0, column=0, sticky="w")
        cb.grid(row=0, column=1, pady=4, padx=8)
        tk.Label(d, text="Số khách (không bắt buộc)", bg=WHITE).grid(row=1, column=0, sticky="w")
        tk.Entry(d, textvariable=kh, width=8).grid(row=1, column=1, sticky="w", pady=4, padx=8)

        def ok():
            t = free[cb.current()]
            self.open_table(t, int(kh.get()) if kh.get().isdigit() else 0)
            d.destroy()
            self.kv, self.sel = t["kv"], t["id"]
            self.refresh_all()
            self.toast(f"Đã mở bàn {t['so']}")

        bar = tk.Frame(d, bg=WHITE)
        bar.grid(row=2, column=0, columnspan=2, pady=(12, 0), sticky="e")
        self.btn(bar, "Hủy", d.destroy).pack(side="left", padx=4)
        self.btn(bar, "Mở bàn", ok, primary=True).pack(side="left")

    def dlg_chuyen(self, src):
        free = self.free_list()
        if not free:
            return messagebox.showinfo("Chuyển bàn", "Hiện không còn bàn trống")
        d = self.dlg("Chuyển bàn")
        cb = ttk.Combobox(d, values=[self.lbl(t) for t in free], state="readonly", width=32)
        cb.current(0)
        tk.Label(d, text=f"Chuyển bàn {src['so']} sang:", bg=WHITE).pack(anchor="w")
        cb.pack(pady=8)

        def ok():
            dst = free[cb.current()]
            d.destroy()
            self.chuyen_ban(src, dst)

        self.btn(d, "Tiếp tục", ok, primary=True).pack(anchor="e")

    def chuyen_ban(self, src, dst):
        if not messagebox.askyesno("Chuyển bàn", f"Chuyển {src['so']} sang {dst['so']}?"):
            return
        dst.update(tt=src["tt"], gio_mo=src["gio_mo"], mon=src["mon"], gop=src["gop"], khach=src["khach"])
        src.update(tt="trong", gio_mo=None, mon=[], gop=[], khach=0)
        self.kv, self.sel = dst["kv"], dst["id"]
        self.refresh_all()
        self.toast(f"Đã chuyển {src['so']} sang {dst['so']}")

    def dlg_gop(self, main):
        others = [t for t in self.tables.values() if t["tt"] == "co_khach" and t["id"] != main["id"]]
        if not others:
            return messagebox.showinfo("Gộp bàn", "Không có bàn nào khác đang có khách")
        d = self.dlg("Gộp bàn")
        tk.Label(d, text=f"Chọn bàn gộp vào {main['so']}:", bg=WHITE).pack(anchor="w")
        lb = tk.Listbox(d, selectmode="multiple", height=min(8, len(others)), width=34)
        for t in others:
            lb.insert("end", f"{self.lbl(t)} - {money(sum(s * g for _, s, g in t['mon']))}")
        lb.pack(pady=8)
        self.btn(d, "Tiếp tục", lambda: (lambda sel: (d.destroy(), self.gop_ban(main, sel)) if sel else None)(
            [others[i] for i in lb.curselection()]), primary=True).pack(anchor="e")

    def gop_ban(self, main, others):
        total = sum(s * g for t in [main] + others for _, s, g in t["mon"])
        names = ", ".join(t["so"] for t in others)
        if not messagebox.askyesno("Gộp bàn", f"Gộp {names} vào {main['so']}?\nTổng tiền sau khi gộp: {money(total)}"):
            return
        for t in others:
            for m in t["mon"]:
                ex = next((x for x in main["mon"] if x[0] == m[0]), None)
                if ex:
                    ex[1] += m[1]
                else:
                    main["mon"].append(list(m))
            main["gop"] += [t["so"]]
            t.update(tt="trong", gio_mo=None, mon=[], gop=[], khach=0)
        main["gop"] = [main["so"]] + main["gop"] if main["so"] not in main["gop"] else main["gop"]
        self.kv, self.sel = main["kv"], main["id"]
        self.refresh_all()
        self.toast("Đã gộp bàn")

    def dlg_tach(self, src):
        free = self.free_list()
        if not free:
            return messagebox.showinfo("Tách bàn", "Hiện không còn bàn trống")
        d = self.dlg("Tách bàn")
        keep, split = deepcopy(src["mon"]), []
        tk.Label(d, text="Giữ ở bàn cũ", bg=WHITE, font=(FONT, 10, "bold")).grid(row=0, column=0)
        tk.Label(d, text="Tách sang bàn mới", bg=WHITE, font=(FONT, 10, "bold")).grid(row=0, column=2)
        l1, l2 = tk.Listbox(d, width=26, height=9, exportselection=False), tk.Listbox(d, width=26, height=9, exportselection=False)
        l1.grid(row=1, column=0)
        l2.grid(row=1, column=2)

        def fill():
            for lb, arr in ((l1, keep), (l2, split)):
                lb.delete(0, "end")
                for ten, sl, _ in arr:
                    lb.insert("end", f"{ten} × {sl}")

        def move(src_l, dst_l, lb):
            if not lb.curselection():
                return
            it = src_l[lb.curselection()[0]]
            q = 1 if it[1] == 1 else simpledialog.askinteger("Số lượng", f"Tách bao nhiêu '{it[0]}'?", parent=d, minvalue=1, maxvalue=it[1])
            if not q:
                return
            it[1] -= q
            if it[1] == 0:
                src_l.remove(it)
            ex = next((x for x in dst_l if x[0] == it[0]), None)
            if ex:
                ex[1] += q
            else:
                dst_l.append([it[0], q, it[2]])
            fill()

        mid = tk.Frame(d, bg=WHITE)
        mid.grid(row=1, column=1, padx=8)
        tk.Button(mid, text="→", command=lambda: move(keep, split, l1)).pack(pady=4)
        tk.Button(mid, text="←", command=lambda: move(split, keep, l2)).pack(pady=4)
        fill()
        cb = ttk.Combobox(d, values=[self.lbl(t) for t in free], state="readonly", width=32)
        cb.current(0)
        tk.Label(d, text="Bàn đích (bàn trống):", bg=WHITE).grid(row=2, column=0, sticky="w", pady=(10, 0))
        cb.grid(row=2, column=2, pady=(10, 0))

        def ok():
            if not keep or not split:
                return messagebox.showwarning("Tách bàn", "Mỗi bên phải còn ít nhất một món", parent=d)
            dst = free[cb.current()]
            src["mon"] = keep
            dst.update(tt="co_khach", gio_mo=src["gio_mo"], mon=split, gop=[], khach=0)
            src["gop"] = []
            d.destroy()
            self.refresh_all()
            self.toast(f"Đã tách sang bàn {dst['so']}")

        bar = tk.Frame(d, bg=WHITE)
        bar.grid(row=3, column=0, columnspan=3, sticky="e", pady=(12, 0))
        self.btn(bar, "Hủy", d.destroy).pack(side="left", padx=4)
        self.btn(bar, "Tách bàn", ok, primary=True).pack(side="left")

    def thanh_toan(self, t):
        total = sum(s * g for _, s, g in t["mon"])
        if messagebox.askyesno("Thanh toán", f"Thanh toán bàn {t['so']}: {money(total)}?"):
            t.update(tt="trong", gio_mo=None, mon=[], gop=[], khach=0)
            self.refresh_all()
            self.toast(f"Đã thanh toán bàn {t['so']}")

    # ------------------------------------------------------------------ chế độ chỉnh sơ đồ
    def bat_chinh(self):
        self.edit, self.snap, self.sel = True, deepcopy(self.tables), None
        self.kv_btns  # giữ nguyên khu vực hiện tại
        self.build_tb_right()
        self.refresh_all()

    def thoat_chinh(self):
        self.edit, self.snap, self.sel = False, None, None
        self.build_tb_right()
        self.refresh_all()

    @staticmethod
    def sig(tables):
        return sorted((t["id"], t["so"], t["cho"], t["x"], t["y"]) for t in tables.values())

    def huy_chinh(self):
        if self.sig(self.tables) != self.sig(self.snap):
            if not messagebox.askyesno("Hủy chỉnh sơ đồ", "Bỏ các thay đổi chưa lưu?"):
                return
        self.tables = self.snap
        self.thoat_chinh()

    def luu_chinh(self):
        self.thoat_chinh()
        self.toast("Đã lưu sơ đồ")

    def dlg_them_ban(self, t=None):
        d = self.dlg("Sửa bàn" if t else "Thêm bàn")
        so, cho = tk.StringVar(value=t["so"] if t else ""), tk.StringVar(value=str(t["cho"]) if t else "4")
        tk.Label(d, text="Số bàn", bg=WHITE).grid(row=0, column=0, sticky="w")
        tk.Entry(d, textvariable=so, width=14).grid(row=0, column=1, pady=4, padx=8)
        tk.Label(d, text="Số chỗ", bg=WHITE).grid(row=1, column=0, sticky="w")
        tk.Entry(d, textvariable=cho, width=14).grid(row=1, column=1, pady=4, padx=8)

        def ok():
            if not so.get().strip() or not cho.get().isdigit() or int(cho.get()) < 1:
                return messagebox.showwarning("Thiếu thông tin", "Nhập số bàn và số chỗ hợp lệ", parent=d)
            if t:
                t["so"], t["cho"] = so.get().strip(), int(cho.get())
            else:
                i = max(self.tables, default=0) + 1
                x, y = 20, 20
                while self.table_at(x + 1, y + 1) or self.table_at(x + CW - 1, y + CH - 1):
                    x += CW + 30
                    if x > 800:
                        x, y = 20, y + CH + 30
                self.tables[i] = dict(id=i, so=so.get().strip(), kv=self.kv, cho=int(cho.get()), x=x, y=y,
                                      tt="trong", gio_mo=None, mon=[], gop=[], khach=0)
            d.destroy()
            self.refresh_all()

        self.btn(d, "Lưu", ok, primary=True).grid(row=2, column=1, sticky="e", pady=(10, 0))

    def xoa_ban(self, t):
        if t["tt"] != "trong":
            return messagebox.showwarning("Không thể xóa", "Bàn đang có khách hoặc đã đặt")
        if messagebox.askyesno("Xóa bàn", f"Xóa bàn {t['so']}?"):
            del self.tables[t["id"]]
            self.sel = None
            self.refresh_all()

    # ------------------------------------------------------------------ tab Đặt bàn
    def build_res_tab(self):
        self.view_date = date.today()
        self.date_var, self.q_var, self.st_var = tk.StringVar(), tk.StringVar(), tk.StringVar(value="Tất cả")
        tb = tk.Frame(self.tab_res, bg=BG)
        tb.pack(fill="x", pady=10)
        self.btn(tb, "‹", lambda: self.shift_day(-1)).pack(side="left")
        e = tk.Entry(tb, textvariable=self.date_var, width=11, justify="center", font=(FONT, 10))
        e.pack(side="left", padx=4, ipady=5)
        e.bind("<Return>", lambda _: self.parse_day())
        self.btn(tb, "›", lambda: self.shift_day(1)).pack(side="left")
        self.btn(tb, "Hôm nay", lambda: self.shift_day(0)).pack(side="left", padx=6)
        self.view_btns = {}
        for key, txt in (("list", "Danh sách"), ("cal", "Lịch ngày")):
            b = tk.Button(tb, text=txt, relief="solid", bd=1, font=(FONT, 10, "bold"), padx=12, pady=5,
                          command=lambda k=key: self.set_res_view(k), cursor="hand2")
            b.pack(side="left")
            self.view_btns[key] = b
        tk.Label(tb, text="Tìm:", bg=BG).pack(side="left", padx=(16, 2))
        q = tk.Entry(tb, textvariable=self.q_var, width=18)
        q.pack(side="left", ipady=4)
        q.bind("<KeyRelease>", lambda _: self.refresh_res())
        cb = ttk.Combobox(tb, textvariable=self.st_var, values=["Tất cả", "Chờ", "Đã đến", "Hủy"], state="readonly", width=9)
        cb.pack(side="left", padx=8)
        cb.bind("<<ComboboxSelected>>", lambda _: self.refresh_res())
        self.btn(tb, "+ Đặt bàn", lambda: self.res_form(), primary=True).pack(side="right")
        self.sum_lbl = tk.Label(self.tab_res, bg=BG, fg=MUTED, font=(FONT, 9))
        self.sum_lbl.pack(anchor="w")
        # danh sách
        self.list_frame = tk.Frame(self.tab_res, bg=BG)
        cols = ("gio", "ten", "sdt", "n", "ban", "ghi", "tt")
        self.tree = ttk.Treeview(self.list_frame, columns=cols, show="headings", selectmode="browse")
        for c, (h, w, a) in zip(cols, [("Giờ đến", 80, "center"), ("Tên khách", 180, "w"), ("SĐT", 120, "w"),
                                       ("Số người", 80, "center"), ("Bàn", 110, "center"), ("Ghi chú", 260, "w"),
                                       ("Trạng thái", 100, "center")]):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=w, anchor=a)
        self.tree.tag_configure("late", foreground="#C62828")
        self.tree.tag_configure("huy", foreground="#9A948F")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda _: self.act_sel(self.res_form))
        bar = tk.Frame(self.list_frame, bg=BG)
        bar.pack(fill="x", pady=8)
        self.btn(bar, "Sửa", lambda: self.act_sel(self.res_form)).pack(side="left", padx=(0, 6))
        self.btn(bar, "Khách đến", lambda: self.act_sel(self.khach_den)).pack(side="left", padx=6)
        self.btn(bar, "Hủy lượt đặt", lambda: self.act_sel(self.huy_dat)).pack(side="left", padx=6)
        tk.Label(bar, text="Chọn một dòng rồi bấm thao tác, hoặc bấm đúp để sửa", bg=BG, fg=MUTED).pack(side="right")
        # lịch ngày
        self.cal_frame = tk.Frame(self.tab_res, bg=BG)
        self.cal = tk.Canvas(self.cal_frame, bg=WHITE, highlightthickness=1, highlightbackground=GREY)
        xs = ttk.Scrollbar(self.cal_frame, orient="horizontal", command=self.cal.xview)
        ys = ttk.Scrollbar(self.cal_frame, orient="vertical", command=self.cal.yview)
        self.cal.configure(xscrollcommand=xs.set, yscrollcommand=ys.set)
        xs.pack(side="bottom", fill="x")
        ys.pack(side="right", fill="y")
        self.cal.pack(fill="both", expand=True)
        self.cal.bind("<Button-1>", self.cal_click)
        self.set_res_view("list")

    def set_res_view(self, k):
        self.res_view = k
        for key, b in self.view_btns.items():
            b.config(bg=CAM_DAM if key == k else WHITE, fg="white" if k == key else TEXT)
        self.list_frame.pack_forget()
        self.cal_frame.pack_forget()
        (self.list_frame if k == "list" else self.cal_frame).pack(fill="both", expand=True)
        self.refresh_res()

    def shift_day(self, n):
        self.view_date = date.today() if n == 0 else self.view_date + timedelta(days=n)
        self.refresh_res()

    def parse_day(self):
        try:
            self.view_date = datetime.strptime(self.date_var.get(), "%d/%m/%Y").date()
        except ValueError:
            pass
        self.refresh_res()

    @staticmethod
    def res_dt(r):
        h, m = r["gio"].split(":")
        return datetime.combine(r["ngay"], time(int(h), int(m)))

    def next_res(self, tid):
        now, best = datetime.now(), None
        for r in self.res:
            if r["ban"] == tid and r["tt"] == "cho" and r["ngay"] == now.date():
                m = (self.res_dt(r) - now).total_seconds() / 60
                if -15 <= m <= 60 and (best is None or self.res_dt(r) < self.res_dt(best)):
                    best = r
        return best

    def sync_reserved(self):
        for t in self.tables.values():
            if t["tt"] in ("trong", "da_dat"):
                t["tt"] = "da_dat" if self.next_res(t["id"]) else "trong"

    def day_res(self):
        q, st = self.q_var.get().strip().lower(), self.st_var.get()
        out = [r for r in self.res if r["ngay"] == self.view_date
               and (not q or q in r["ten"].lower() or q in r["sdt"])
               and (st == "Tất cả" or RES_ST[r["tt"]][0] == st)]
        return sorted(out, key=lambda r: (r["tt"] == "huy", r["gio"]))

    def ban_name(self, r):
        return self.tables[r["ban"]]["so"] if r["ban"] in self.tables else "Chưa xếp bàn"

    def refresh_res(self):
        self.date_var.set(self.view_date.strftime("%d/%m/%Y"))
        rows = self.day_res()
        act = [r for r in rows if r["tt"] != "huy"]
        self.sum_lbl.config(text=f"{len(act)} lượt đặt · {sum(r['n'] for r in act)} khách")
        if self.res_view == "list":
            self.tree.delete(*self.tree.get_children())
            if not rows:
                self.tree.insert("", "end", values=("", "Chưa có lượt đặt bàn nào / Không tìm thấy lượt đặt phù hợp", "", "", "", "", ""))
            now = datetime.now()
            for r in rows:
                late = r["tt"] == "cho" and (now - self.res_dt(r)).total_seconds() > 900
                tag = "huy" if r["tt"] == "huy" else ("late" if late else "")
                self.tree.insert("", "end", iid=str(r["id"]), tags=(tag,),
                                 values=(r["gio"], r["ten"], r["sdt"], r["n"], self.ban_name(r), r["ghi"], RES_ST[r["tt"]][0]))
        else:
            self.draw_cal()

    def act_sel(self, fn):
        s = self.tree.selection()
        r = next((x for x in self.res if s and str(x["id"]) == s[0]), None)
        if r:
            fn(r)
        else:
            messagebox.showinfo("Chưa chọn", "Hãy chọn một lượt đặt trong bảng")

    def overlap(self, r):
        if not r["ban"]:
            return False
        return any(o is not r and o["ban"] == r["ban"] and o["ngay"] == r["ngay"] and o["tt"] != "huy"
                   and abs(mins(o["gio"]) - mins(r["gio"])) < RES_MIN for o in self.res)

    # --- lịch ngày
    LEFT, TOP, CWC, RH = 60, 34, 96, 26

    def cal_cols(self):
        ts = sorted(self.tables.values(), key=lambda t: (KV.index(t["kv"]), t["so"]))
        return [None] + [t["id"] for t in ts]

    def draw_cal(self):
        c, L, T, W, H = self.cal, self.LEFT, self.TOP, self.CWC, self.RH
        c.delete("all")
        cols, slots = self.cal_cols(), (CLOSE_H - OPEN_H) * 2
        for i, tid in enumerate(cols):
            c.create_text(L + i * W + W / 2, T / 2, text="Chưa xếp" if tid is None else self.tables[tid]["so"],
                          font=(FONT, 10, "bold"))
            c.create_line(L + i * W, 0, L + i * W, T + slots * H, fill="#EEE9E6")
        for s in range(slots + 1):
            y = T + s * H
            c.create_line(0, y, L + len(cols) * W, y, fill="#EEE9E6")
            if s % 2 == 0 and s < slots:
                c.create_text(L - 8, y + 2, anchor="ne", text=f"{OPEN_H + s // 2}:00", font=(FONT, 9), fill=MUTED)
        for r in self.day_res():
            if r["ban"] not in cols:
                continue
            i, st = cols.index(r["ban"]), RES_ST[r["tt"]]
            y0 = T + (mins(r["gio"]) - OPEN_H * 60) / 30 * H
            warn = self.overlap(r)
            c.create_rectangle(L + i * W + 3, y0, L + (i + 1) * W - 3, y0 + RES_MIN / 30 * H - 2, fill=st[1],
                               outline=VANG if warn else st[2], width=3 if warn else 1, tags=(f"r{r['id']}",))
            c.create_text(L + i * W + 8, y0 + 5, anchor="nw", width=W - 16, tags=(f"r{r['id']}",), fill=st[2],
                          text=f"{r['gio']} {r['ten']}\n{r['n']} người" + ("\n⚠ trùng giờ" if warn else ""), font=(FONT, 8, "bold"))
        c.configure(scrollregion=(0, 0, L + len(cols) * W, T + slots * H + 4))

    def cal_click(self, e):
        c = self.cal
        x, y = c.canvasx(e.x), c.canvasy(e.y)
        for it in c.find_overlapping(x, y, x, y):
            for tg in c.gettags(it):
                if tg.startswith("r") and tg[1:].isdigit():
                    return self.res_form(next(r for r in self.res if r["id"] == int(tg[1:])))
        cols, i = self.cal_cols(), int((x - self.LEFT) // self.CWC)
        if 0 <= i < len(cols) and y >= self.TOP:
            m = OPEN_H * 60 + int((y - self.TOP) // self.RH) * 30
            self.res_form(ban=cols[i], gio=f"{m // 60:02d}:{m % 60:02d}")

    # --- form đặt bàn
    def free_tables(self, ngay, gio, n, ignore=None, keep=None):
        out = []
        for t in sorted(self.tables.values(), key=lambda t: (KV.index(t["kv"]), t["so"])):
            if t["id"] != keep and t["cho"] < n:
                continue
            clash = any(o["ban"] == t["id"] and o["ngay"] == ngay and o["tt"] != "huy" and o is not ignore
                        and abs(mins(o["gio"]) - mins(gio)) < RES_MIN for o in self.res)
            if t["id"] == keep or not clash:
                out.append(t)
        return out

    def res_form(self, r=None, ban=None, gio=None):
        d = self.dlg("Sửa đặt bàn" if r else "Đặt bàn mới")
        V = dict(ten=tk.StringVar(value=r["ten"] if r else ""), sdt=tk.StringVar(value=r["sdt"] if r else ""),
                 n=tk.StringVar(value=str(r["n"]) if r else "2"),
                 ngay=tk.StringVar(value=(r["ngay"] if r else self.view_date).strftime("%d/%m/%Y")),
                 gio=tk.StringVar(value=r["gio"] if r else (gio or "18:00")),
                 tt=tk.StringVar(value=r["tt"] if r else "cho"))
        keep = r["ban"] if r else ban
        slots = [f"{h:02d}:{m:02d}" for h in range(OPEN_H, CLOSE_H) for m in (0, 15, 30, 45)]
        form = [("Tên khách *", tk.Entry(d, textvariable=V["ten"], width=30)),
                ("Số điện thoại *", tk.Entry(d, textvariable=V["sdt"], width=30)),
                ("Số người *", tk.Spinbox(d, from_=1, to=50, textvariable=V["n"], width=8)),
                ("Ngày đến *", tk.Entry(d, textvariable=V["ngay"], width=14)),
                ("Giờ đến *", ttk.Combobox(d, textvariable=V["gio"], values=slots, width=10, state="readonly"))]
        for i, (lab, w) in enumerate(form):
            tk.Label(d, text=lab, bg=WHITE).grid(row=i, column=0, sticky="w", pady=4)
            w.grid(row=i, column=1, sticky="w", padx=10)
        ban_cb = ttk.Combobox(d, width=28, state="readonly")
        tk.Label(d, text="Bàn", bg=WHITE).grid(row=5, column=0, sticky="w", pady=4)
        ban_cb.grid(row=5, column=1, sticky="w", padx=10)
        warn = tk.Label(d, text="", bg=WHITE, fg="#B26A00", font=(FONT, 9))
        warn.grid(row=6, column=1, sticky="w", padx=10)
        tk.Label(d, text="Ghi chú", bg=WHITE).grid(row=7, column=0, sticky="nw", pady=4)
        ghi = tk.Text(d, width=30, height=3)
        ghi.grid(row=7, column=1, padx=10, pady=4)
        ghi.insert("1.0", r["ghi"] if r else "")
        tk.Label(d, text="Trạng thái *", bg=WHITE).grid(row=8, column=0, sticky="w", pady=4)
        sf = tk.Frame(d, bg=WHITE)
        sf.grid(row=8, column=1, sticky="w", padx=10)
        for k, (txt, _, _) in RES_ST.items():
            tk.Radiobutton(sf, text=txt, value=k, variable=V["tt"], indicatoron=0, padx=12, pady=4,
                           selectcolor="#FDE3DD").pack(side="left", padx=2)
        st = dict(ids=[None])

        def refill(*_):
            try:
                n, ng = int(V["n"].get()), datetime.strptime(V["ngay"].get(), "%d/%m/%Y").date()
            except ValueError:
                return
            cur = st["ids"][ban_cb.current()] if ban_cb.current() >= 0 else keep
            ts = self.free_tables(ng, V["gio"].get(), n, ignore=r, keep=cur)
            st["ids"] = [None] + [t["id"] for t in ts]
            ban_cb["values"] = ["Chưa xếp bàn"] + [self.lbl(t) for t in ts]
            ban_cb.current(st["ids"].index(cur) if cur in st["ids"] else 0)
            t = self.tables.get(st["ids"][ban_cb.current()])
            warn.config(text=f"Bàn này chỉ có {t['cho']} chỗ" if t and t["cho"] < n else "")

        for w in (form[2][1], form[3][1]):
            w.bind("<KeyRelease>", refill)
            w.bind("<FocusOut>", refill)
        form[2][1].bind("<ButtonRelease-1>", refill)
        form[4][1].bind("<<ComboboxSelected>>", refill)
        ban_cb.bind("<<ComboboxSelected>>", refill)
        refill()
        snap = lambda: (*(v.get() for v in V.values()), ghi.get("1.0", "end").strip(), ban_cb.current())
        before = snap()

        def close():
            if snap() != before and not messagebox.askyesno("Đóng form", "Bỏ thông tin đang nhập dở?", parent=d):
                return
            d.destroy()

        def save():
            try:
                ng = datetime.strptime(V["ngay"].get(), "%d/%m/%Y").date()
                n = int(V["n"].get())
            except ValueError:
                return messagebox.showwarning("Sai dữ liệu", "Ngày (dd/mm/yyyy) và số người chưa hợp lệ", parent=d)
            if not V["ten"].get().strip():
                return messagebox.showwarning("Thiếu thông tin", "Nhập tên khách", parent=d)
            if not re.fullmatch(r"0\d{9}", V["sdt"].get().strip()):
                return messagebox.showwarning("Sai số điện thoại", "SĐT gồm 10 chữ số, bắt đầu bằng 0", parent=d)
            if n < 1 or (not r and ng < date.today()):
                return messagebox.showwarning("Sai dữ liệu", "Số người tối thiểu 1; không chọn ngày đã qua", parent=d)
            want = V["tt"].get()
            data = dict(ten=V["ten"].get().strip(), sdt=V["sdt"].get().strip(), n=n, ngay=ng, gio=V["gio"].get(),
                        ban=st["ids"][ban_cb.current()], ghi=ghi.get("1.0", "end").strip(),
                        tt="cho" if want == "da_den" and (not r or r["tt"] == "cho") else want)
            if r:
                r.update(data)
                rec = r
            else:
                rec = dict(id=max([x["id"] for x in self.res], default=0) + 1, ly_do="", **data)
                self.res.append(rec)
            d.destroy()
            if want == "da_den" and data["tt"] == "cho":
                self.khach_den(rec)
            self.view_date = ng
            self.refresh_all()
            self.toast("Đã lưu đặt bàn")

        bar = tk.Frame(d, bg=WHITE)
        bar.grid(row=9, column=0, columnspan=2, sticky="e", pady=(12, 0))
        self.btn(bar, "Hủy", close).pack(side="left", padx=4)
        self.btn(bar, "Lưu đặt bàn", save, primary=True).pack(side="left")
        d.protocol("WM_DELETE_WINDOW", close)

    # --- trạng thái đặt bàn
    def khach_den(self, r):
        if not r or r["tt"] != "cho":
            return
        t = self.tables.get(r["ban"])
        if not t:
            return messagebox.showwarning("Chưa xếp bàn", "Hãy chọn bàn cho lượt đặt này trước khi mở bàn")
        if t["tt"] not in ("trong", "da_dat"):
            return messagebox.showwarning("Bàn đang bận", f"Bàn {t['so']} đang có khách")
        self.open_table(t, r["n"])
        r["tt"] = "da_den"
        self.kv, self.sel = t["kv"], t["id"]
        self.refresh_all()
        self.toast(f"Đã mở bàn {t['so']} cho {r['ten']}")

    def huy_dat(self, r):
        if not r or r["tt"] != "cho":
            return messagebox.showinfo("Hủy đặt", "Chỉ hủy được lượt đặt đang ở trạng thái Chờ")
        ly_do = simpledialog.askstring("Hủy đặt bàn", f"Hủy lượt đặt của {r['ten']}?\nLý do (không bắt buộc):", parent=self)
        if ly_do is None:
            return
        r.update(tt="huy", ly_do=ly_do)
        self.refresh_all()
        self.toast("Đã hủy đặt bàn")

    def xem_dat(self, r):
        if r:
            messagebox.showinfo("Thông tin đặt bàn", f"{r['ten']} · {r['sdt']}\n{r['n']} người · {r['gio']}\nGhi chú: {r['ghi'] or '-'}")

    # ------------------------------------------------------------------ cập nhật định kỳ
    def tick(self):
        self.blink = not self.blink
        self.cv.itemconfigure("warn", outline=VANG if self.blink else STATUS["da_dat"]["bd"])
        self.ticks += 1
        if self.ticks % 60 == 0 and not self.drag:
            self.refresh_all()
        self.after(1000, self.tick)


if __name__ == "__main__":
    App().mainloop()