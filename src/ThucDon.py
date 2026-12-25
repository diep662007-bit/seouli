def ket_noi():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def get_db():
    if "db" not in g:
        g.db = ket_noi()
    return g.db


@app.teardown_appcontext
def dong_db(_):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def khoi_tao_db():
    """Tạo bảng và nhập dữ liệu mẫu nếu database còn trống."""
    os.makedirs(THU_MUC_ANH, exist_ok=True)
    db = ket_noi()
    db.executescript(SCHEMA)
    if db.execute("SELECT COUNT(*) FROM danh_muc").fetchone()[0] == 0:
        db.executemany("INSERT INTO danh_muc (id, ten) VALUES (?, ?)", list(enumerate(DANH_MUC_MAU, 1)))
    if db.execute("SELECT COUNT(*) FROM mon").fetchone()[0] == 0:
        db.executemany(
            "INSERT INTO mon (ten, danh_muc_id, gia_ban, gia_von, trang_thai) VALUES (?,?,?,?,?)", MON_MAU)
        db.executemany("INSERT INTO combo (ten, gia_combo, trang_thai) VALUES (?,?,?)", [
            ("Combo mỳ + trà", 65000, "dang_ban"),
            ("Combo mỳ + trứng + trà", 69000, "dang_ban"),
            ("Combo bạn bè", 129000, "ngung_ban"),
        ])
        db.executemany("INSERT INTO combo_mon (combo_id, mon_id, so_luong) VALUES (?,?,?)", [
            (1, 1, 1), (1, 5, 1),
            (2, 2, 1), (2, 4, 1), (2, 5, 1),
            (3, 1, 2), (3, 5, 2),
        ])
        db.executemany("INSERT INTO khuyen_mai (loai, mon_id, noi_dung, trang_thai) VALUES (?,?,?,?)", [
            ("Khung giờ vàng", 2, "Giảm 20% · 14:00–16:00 · Thứ 2–Thứ 6", "dang_chay"),
            ("Mua 1 tặng 1", 5, "Cuối tuần · tối đa 2 lượt mỗi đơn", "sap_dien_ra"),
            ("Giảm theo món", 8, "Giảm 5.000đ · đến 31/12", "dang_chay"),
        ])
    db.commit()
    db.close()


# ===================== HÀM HỖ TRỢ =====================
def loi_json(thong_bao, ma=400):
    return jsonify({"thong_bao": thong_bao}), ma


def lay_mon(id_mon):
    row = get_db().execute(
        """SELECT m.*, d.ten AS danh_muc FROM mon m
           JOIN danh_muc d ON d.id = m.danh_muc_id WHERE m.id = ?""", (id_mon,)).fetchone()
    return dict(row) if row else None


def doc_du_lieu_mon():
    """Đọc và kiểm tra dữ liệu form. Trả về (dữ liệu, thông báo lỗi)."""
    f = request.form
    ten = f.get("ten", "").strip()
    if not ten:
        return None, "Nhập tên món."
    try:
        gia_ban = int(f.get("gia_ban", ""))
        gia_von = int(f.get("gia_von") or 0)
        danh_muc_id = int(f.get("danh_muc_id", ""))
    except ValueError:
        return None, "Giá và danh mục phải là số."
    if gia_ban <= 0:
        return None, "Giá bán phải lớn hơn 0."
    if gia_von < 0:
        return None, "Giá vốn không được âm."
    if not get_db().execute("SELECT 1 FROM danh_muc WHERE id = ?", (danh_muc_id,)).fetchone():
        return None, "Danh mục không tồn tại."
    trang_thai = f.get("trang_thai", "dang_ban")
    if trang_thai not in TRANG_THAI_MON:
        return None, "Trạng thái không hợp lệ."
    return {
        "ten": ten[:80], "danh_muc_id": danh_muc_id, "gia_ban": gia_ban, "gia_von": gia_von,
        "mo_ta": f.get("mo_ta", "").strip()[:300], "trang_thai": trang_thai,
    }, None


def luu_anh(file):
    """Lưu ảnh upload, trả về đường dẫn để ghi vào cột hinh_anh (None nếu không có ảnh)."""
    if file is None or not file.filename:
        return None
    data = file.read(ANH_TOI_DA + 1)
    if len(data) > ANH_TOI_DA:
        raise ValueError("Ảnh quá lớn. Chọn ảnh tối đa 2MB.")
    # Kiểm tra bằng nội dung file, không tin vào đuôi tên file
    if data.startswith(b"\xff\xd8\xff"):
        duoi = ".jpg"
    elif data.startswith(b"\x89PNG\r\n\x1a\n"):
        duoi = ".png"
    else:
        raise ValueError("Chỉ nhận ảnh JPG hoặc PNG.")
    # Đổi tên (thời gian + mã ngẫu nhiên) để không bị trùng
    ten_file = f"mon-{int(time.time())}-{secrets.token_hex(3)}{duoi}"
    os.makedirs(THU_MUC_ANH, exist_ok=True)
    with open(os.path.join(THU_MUC_ANH, ten_file), "wb") as fh:
        fh.write(data)
    return TIEN_TO_ANH + ten_file


def xoa_file_anh(duong_dan):
    if duong_dan and duong_dan.startswith(TIEN_TO_ANH):
        try:
            os.remove(os.path.join(THU_MUC_ANH, os.path.basename(duong_dan)))
        except OSError:
            pass


# ===================== TRANG CHỦ =====================
@app.get("/")
def trang_chu():
    return app.send_static_file("index.html")


# ===================== API DANH MỤC =====================
@app.get("/api/danh-muc")
def ds_danh_muc():
    rows = get_db().execute("SELECT id, ten FROM danh_muc ORDER BY id").fetchall()
    return jsonify([dict(r) for r in rows])


# ===================== API MÓN ĂN =====================
@app.get("/api/mon")
def ds_mon():
    rows = get_db().execute(
        """SELECT m.*, d.ten AS danh_muc FROM mon m
           JOIN danh_muc d ON d.id = m.danh_muc_id ORDER BY m.id""").fetchall()
    return jsonify([dict(r) for r in rows])


@app.post("/api/mon")
def them_mon():
    du_lieu, loi = doc_du_lieu_mon()
    if loi:
        return loi_json(loi)
    try:
        hinh_anh = luu_anh(request.files.get("anh")) or ""
    except ValueError as e:
        return loi_json(str(e))
    db = get_db()
    cur = db.execute(
        """INSERT INTO mon (ten, danh_muc_id, gia_ban, gia_von, mo_ta, hinh_anh, trang_thai)
           VALUES (:ten, :danh_muc_id, :gia_ban, :gia_von, :mo_ta, :hinh_anh, :trang_thai)""",
        {**du_lieu, "hinh_anh": hinh_anh})
    db.commit()
    return jsonify(lay_mon(cur.lastrowid)), 201


@app.put("/api/mon/<int:id_mon>")
def sua_mon(id_mon):
    cu = lay_mon(id_mon)
    if not cu:
        return loi_json("Không tìm thấy món.", 404)
    du_lieu, loi = doc_du_lieu_mon()
    if loi:
        return loi_json(loi)
    try:
        anh_moi = luu_anh(request.files.get("anh"))
    except ValueError as e:
        return loi_json(str(e))
    db = get_db()
    db.execute(
        """UPDATE mon SET ten=:ten, danh_muc_id=:danh_muc_id, gia_ban=:gia_ban, gia_von=:gia_von,
           mo_ta=:mo_ta, hinh_anh=:hinh_anh, trang_thai=:trang_thai WHERE id=:id""",
        {**du_lieu, "hinh_anh": anh_moi or cu["hinh_anh"], "id": id_mon})
    db.commit()
    if anh_moi:
        xoa_file_anh(cu["hinh_anh"])      # xóa ảnh cũ cho đỡ rác
    return jsonify(lay_mon(id_mon))


@app.patch("/api/mon/<int:id_mon>/trang-thai")
def doi_trang_thai(id_mon):
    trang_thai = (request.get_json(silent=True) or {}).get("trang_thai")
    if trang_thai not in TRANG_THAI_MON:
        return loi_json("Trạng thái không hợp lệ.")
    db = get_db()
    cur = db.execute("UPDATE mon SET trang_thai = ? WHERE id = ?", (trang_thai, id_mon))
    db.commit()
    if cur.rowcount == 0:
        return loi_json("Không tìm thấy món.", 404)
    return jsonify(lay_mon(id_mon))


@app.delete("/api/mon/<int:id_mon>")
def xoa_mon(id_mon):
    mon = lay_mon(id_mon)
    if not mon:
        return loi_json("Không tìm thấy món.", 404)
    db = get_db()
    dang_dung = db.execute(
        "SELECT (SELECT COUNT(*) FROM combo_mon WHERE mon_id = ?) + "
        "(SELECT COUNT(*) FROM khuyen_mai WHERE mon_id = ?)", (id_mon, id_mon)).fetchone()[0]
    if dang_dung:
        return loi_json("Món này đang nằm trong combo hoặc khuyến mãi. "
                        "Hãy chuyển sang \"Ngừng bán\" thay vì xóa.", 409)
    # Làm sau: nếu món đã nằm trong đơn hàng cũng nên chặn xóa như trên.
    db.execute("DELETE FROM mon WHERE id = ?", (id_mon,))
    db.commit()
    xoa_file_anh(mon["hinh_anh"])
    return jsonify({"da_xoa": id_mon})


# ===================== API COMBO & KHUYẾN MÃI (chỉ đọc) =====================
@app.get("/api/combo")
def ds_combo():
    db = get_db()
    ket_qua = []
    for c in db.execute("SELECT * FROM combo ORDER BY id").fetchall():
        mon = db.execute(
            """SELECT m.ten, m.gia_ban, cm.so_luong FROM combo_mon cm
               JOIN mon m ON m.id = cm.mon_id WHERE cm.combo_id = ?""", (c["id"],)).fetchall()
        gia_goc = sum(m["gia_ban"] * m["so_luong"] for m in mon)
        thanh_phan = ", ".join((f"{m['so_luong']} × " if m["so_luong"] > 1 else "") + m["ten"] for m in mon)
        ket_qua.append({
            "id": c["id"], "ten": c["ten"], "thanh_phan": thanh_phan, "gia_combo": c["gia_combo"],
            "gia_goc": gia_goc, "tiet_kiem": max(gia_goc - c["gia_combo"], 0), "trang_thai": c["trang_thai"],
        })
    return jsonify(ket_qua)


@app.get("/api/khuyen-mai")
def ds_khuyen_mai():
    rows = get_db().execute(
        """SELECT k.id, k.loai, m.ten AS mon_ten, k.noi_dung, k.trang_thai
           FROM khuyen_mai k JOIN mon m ON m.id = k.mon_id ORDER BY k.id""").fetchall()
    return jsonify([dict(r) for r in rows])


@app.errorhandler(413)
def file_qua_lon(_):
    return loi_json("Ảnh quá lớn. Chọn ảnh tối đa 2MB.", 413)


if __name__ == "__main__":
    khoi_tao_db()
    app.run(debug=True)