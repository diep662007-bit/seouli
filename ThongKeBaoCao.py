
DO, DO_DAM, VANG, XAM = "#E8452C", "#C93A22", "#F5A623", "#C4C4C4"

st.set_page_config(page_title="Báo cáo | Mỳ cay Seouly", page_icon="🍜", layout="wide")
st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700&display=swap');
html, body, p, h1, h2, h3, label, input, button {{font-family:'Be Vietnam Pro',sans-serif !important}}
h1 {{border-left:8px solid {DO}; padding-left:14px !important}}
[data-testid="stMetricValue"] {{color:{DO_DAM}; font-weight:700}}
</style>""", unsafe_allow_html=True)

# tên món: (danh mục, giá bán, giá vốn)
MON = {
    "Mỳ cay hải sản": ("Mỳ", 59000, 25000), "Mỳ cay bò": ("Mỳ", 55000, 24000),
    "Mỳ cay gà": ("Mỳ", 49000, 19000), "Mỳ cay kim chi": ("Mỳ", 45000, 17000),
    "Xúc xích thêm": ("Topping", 10000, 5000), "Phô mai": ("Topping", 12000, 6000),
    "Trà đào cam sả": ("Đồ uống", 25000, 8000), "Coca": ("Đồ uống", 15000, 9000),
    "Kimbap": ("Món phụ", 30000, 14000), "Tokbokki": ("Món phụ", 35000, 15000),
    "Combo mỳ + trà": ("Combo", 65000, 30000),
}
# tên chương trình: (loại, trạng thái)
KM = {
    "Giờ vàng buổi chiều": ("Khung giờ vàng", "Đang chạy"),
    "Cuối tuần mua 1 tặng 1": ("Mua 1 tặng 1", "Đang chạy"),
    "Giảm 5.000đ mỳ gà": ("Giảm theo món", "Đang chạy"),
}


def tien(x):
    return f"{x:,.0f}đ".replace(",", ".")


@st.cache_data
def du_lieu(hom_nay):
    """Đơn hàng mẫu. Khi nối database, chỉ cần thay hàm này."""
    r = random.Random(42)
    rows, ma = [], 0
    for i in range(800, -1, -1):
        ngay = hom_nay - timedelta(days=i)
        for _ in range(r.randint(8, 20)):
            ma += 1
            gio = datetime.combine(ngay, time(r.randint(10, 21), r.randint(0, 59)))
            kenh = r.choices(["Tại quán", "Mang đi"], [7, 3])[0]
            don = dict(
                ma=f"HD{ma:05d}", thoi_gian=gio, kenh=kenh,
                ban=r.randint(1, 12) if kenh == "Tại quán" else None,
                thanh_toan=r.choice(["Tiền mặt", "Chuyển khoản", "QR", "Thẻ"]),
                trang_thai=r.choices(["Đã thanh toán", "Đã hủy"], [97, 3])[0],
            )
            for ten in r.sample(list(MON), r.randint(1, 3)):
                loai, gia, von = MON[ten]
                sl, km, giam = r.randint(1, 2), None, 0
                if ten == "Mỳ cay gà":
                    km, giam = "Giảm 5.000đ mỳ gà", 5000 * sl
                elif loai == "Mỳ" and gio.weekday() >= 5 and r.random() < 0.2:
                    km, sl, giam = "Cuối tuần mua 1 tặng 1", 2, gia
                elif gio.weekday() < 5 and 14 <= gio.hour < 16:
                    km, giam = "Giờ vàng buổi chiều", int(gia * sl * 0.2)
                rows.append(dict(don, mon=ten, danh_muc=loai, so_luong=sl, gia_ban=gia,
                                 khuyen_mai=km, tien_giam=giam,
                                 doanh_thu=gia * sl - giam, gia_von=von * sl))
    df = pd.DataFrame(rows)
    df["loi_nhuan"] = df.doanh_thu - df.gia_von
    df["ngay"] = df.thoi_gian.dt.date
    return df


def loc(df, tu, den, kenh):
    m = (df.ngay >= tu) & (df.ngay <= den) & (df.trang_thai == "Đã thanh toán")
    if kenh != "Tất cả":
        m &= df.kenh == kenh
    return df[m]


def chi_so(df):
    dt, so = df.doanh_thu.sum(), df.ma.nunique()
    return [dt, so, dt / so if so else 0, df.loi_nhuan.sum()]


def theo_ky(df, nhom, lech=0):
    """Gộp theo Ngày/Tuần/Tháng/Năm. `lech` dời kỳ trước lên để so cùng cột."""
    t = pd.to_datetime(df.ngay) + pd.Timedelta(days=lech)
    ky = t.dt.to_period({"Ngày": "D", "Tuần": "W", "Tháng": "M", "Năm": "Y"}[nhom])
    return df.groupby(ky).agg(so_don=("ma", "nunique"), doanh_thu=("doanh_thu", "sum"),
                              gia_von=("gia_von", "sum"), loi_nhuan=("loi_nhuan", "sum"))


def nhan_ky(p, nhom):
    if nhom == "Tuần":
        return f"Tuần {p.start_time:%d/%m/%Y}"
    return p.strftime({"Ngày": "%d/%m/%Y", "Tháng": "%m/%Y", "Năm": "%Y"}[nhom])


def bang(df, cot_tien=(), **kw):
    fmt = {c: tien for c in cot_tien}
    return st.dataframe(df.style.format(fmt), hide_index=True, width="stretch", **kw)


def phan_trang(df, key):
    so_trang = max(1, -(-len(df) // 10))
    if st.session_state.get(key, 1) > so_trang:
        st.session_state[key] = 1
    trang = st.number_input(f"Trang (tổng {so_trang})", 1, so_trang, key=key)
    return df.iloc[(trang - 1) * 10: trang * 10]


def ve(fig, cao=320):
    fig.update_layout(height=cao, margin=dict(l=0, r=0, t=10, b=0),
                      legend=dict(orientation="h"), xaxis_title=None, yaxis_title=None)
    st.plotly_chart(fig, width="stretch")


def xuat_excel(df):
    buf = io.BytesIO()
    df.to_excel(buf, index=False)
    return buf.getvalue()


def xuat_pdf(df, tieu_de):
    """Cần font có tiếng Việt (Arial hoặc DejaVu); không có thì trả về None."""
    fonts = ["C:/Windows/Fonts/arial.ttf", "/Library/Fonts/Arial.ttf",
             "/System/Library/Fonts/Supplemental/Arial.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    font = next((f for f in fonts if Path(f).exists()), None)
    if not font:
        return None
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Table

    pdfmetrics.registerFont(TTFont("VN", font))
    buf = io.BytesIO()
    style = getSampleStyleSheet()["Title"]
    style.fontName = "VN"
    data = [list(df.columns)] + df.astype(str).values.tolist()
    table = Table(data, repeatRows=1, style=[
        ("FONTNAME", (0, 0), (-1, -1), "VN"), ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#FDE3B5"))])
    SimpleDocTemplate(buf, pagesize=landscape(A4)).build([Paragraph(tieu_de, style), table])
    return buf.getvalue()


@st.dialog("Chi tiết hóa đơn", width="large")
def chi_tiet(d):
    h = d.iloc[0]
    ban = f", bàn {int(h.ban)}" if pd.notna(h.ban) else ""
    st.write(f"**{h.ma}**, {h.thoi_gian:%d/%m/%Y %H:%M}, {h.kenh}{ban}")
    ct = pd.DataFrame({"Món": d.mon, "Số lượng": d.so_luong, "Đơn giá": d.gia_ban,
                       "Thành tiền": d.so_luong * d.gia_ban})
    bang(ct, ["Đơn giá", "Thành tiền"])
    st.write(f"Giảm giá: {tien(d.tien_giam.sum())}")
    st.subheader(f"Tổng tiền: {tien(d.doanh_thu.sum())}")
    html = (f"<meta charset='utf-8'><body onload='print()'><h2>Mỳ cay Seouly</h2>"
            f"<p>{h.ma} - {h.thoi_gian:%d/%m/%Y %H:%M}{ban}</p>{ct.to_html(index=False)}"
            f"<p>Giảm: {tien(d.tien_giam.sum())}</p><h3>Tổng: {tien(d.doanh_thu.sum())}</h3>")
    a, b = st.columns(2)
    a.download_button("In hóa đơn", html, f"{h.ma}.html", "text/html", type="primary")
    if b.button("Đóng"):
        st.rerun()


# ---------- Giao diện ----------
with st.sidebar:
    st.header("🍜 Mỳ cay Seouly")
    for muc in ["Tổng quan", "Bán hàng (POS)", "Thực đơn", "Kho", "Báo cáo"]:
        st.button(muc, width="stretch", type="primary" if muc == "Báo cáo" else "secondary")

trai, phai = st.columns([4, 1], vertical_alignment="center")
trai.title("Báo cáo và Thống kê")
phai.markdown("👤 **Quản lý**")

hom_nay = date.today()
data = du_lieu(hom_nay)

ky = st.segmented_control("Khoảng thời gian", ["Hôm nay", "7 ngày", "30 ngày", "Tháng này",
                          "Năm nay", "Tùy chọn"], default="7 ngày") or "7 ngày"
tu = {"Hôm nay": hom_nay, "7 ngày": hom_nay - timedelta(6),
      "30 ngày": hom_nay - timedelta(29), "Tháng này": hom_nay.replace(day=1),
      "Năm nay": hom_nay.replace(month=1, day=1)}.get(ky, hom_nay - timedelta(6))
den = hom_nay
if ky == "Tùy chọn":
    a, b = st.columns(2)
    tu = a.date_input("Từ ngày", tu, format="DD/MM/YYYY")
    den = b.date_input("Đến ngày", den, format="DD/MM/YYYY")
    if tu > den:
        st.error("Từ ngày đang sau Đến ngày. Hãy chọn lại.")
        st.stop()

c1, c2, c3 = st.columns([2, 2, 1], vertical_alignment="bottom")
kenh = c1.selectbox("Kênh bán", ["Tất cả", "Tại quán", "Mang đi"])
so_sanh = c2.toggle("So sánh kỳ trước")
o_xuat = c3.popover("Xuất file", width="stretch")

so_ngay = (den - tu).days + 1
df = loc(data, tu, den, kenh)
truoc = loc(data, tu - timedelta(so_ngay), tu - timedelta(1), kenh)
rong = df.empty

tab = st.radio("Báo cáo", ["Doanh thu", "Món ăn", "Hóa đơn", "Khuyến mãi"],
               horizontal=True, label_visibility="collapsed")
xuat = pd.DataFrame()

if rong:
    st.info("Chưa có đơn hàng trong khoảng thời gian này")

elif tab == "Doanh thu":
    for cot, ten, nay, cu in zip(st.columns(4), ["Doanh thu", "Số đơn", "Trung bình mỗi đơn",
                                 "Lợi nhuận gộp"], chi_so(df), chi_so(truoc)):
        delta = None
        if so_sanh:
            delta = f"{(nay - cu) / cu:+.0%} so với kỳ trước" if cu else "—"
        cot.metric(ten, f"{nay:,}" if ten == "Số đơn" else tien(nay), delta,
                   delta_color="off" if delta == "—" else "normal", border=True)
    trai, phai = st.columns([2, 1])
    with trai:
        st.subheader("Doanh thu theo thời gian")
        nhom = st.radio("Nhóm theo", ["Ngày", "Tuần", "Tháng", "Năm"], horizontal=True)
        g = theo_ky(df, nhom)
        fig = go.Figure(go.Bar(x=[nhan_ky(p, nhom) for p in g.index], y=g.doanh_thu,
                               name="Kỳ này", marker_color=DO))
        if so_sanh and not truoc.empty:
            t = theo_ky(truoc, nhom, so_ngay)
            fig.add_bar(x=[nhan_ky(p, nhom) for p in t.index], y=t.doanh_thu,
                        name="Kỳ trước", marker_color=XAM)
        fig.update_xaxes(type="category")
        ve(fig, 420)
    with phai:
        st.subheader("Phương thức thanh toán")
        ve(px.pie(df, names="thanh_toan", values="doanh_thu",
                  color_discrete_sequence=[DO, VANG, DO_DAM, XAM]), 260)
        st.subheader("Kênh bán")
        k = df.groupby("kenh", as_index=False).doanh_thu.sum()
        ve(px.bar(k, x="doanh_thu", y="kenh", orientation="h",
                  color_discrete_sequence=[VANG]), 150)
    xuat = g.reset_index(drop=True)
    xuat.insert(0, "Thời gian", [nhan_ky(p, nhom) for p in g.index])
    xuat.columns = ["Thời gian", "Số đơn", "Doanh thu", "Giá vốn", "Lợi nhuận"]
    tong = ["Tổng cộng", *xuat.iloc[:, 1:].sum()]
    xuat.loc[len(xuat)] = tong
    bang(xuat, ["Doanh thu", "Giá vốn", "Lợi nhuận"])

elif tab == "Món ăn":
    g = df.groupby("mon")[["so_luong", "doanh_thu", "loi_nhuan"]].sum()
    g = g.reindex(list(MON), fill_value=0)
    g.insert(0, "danh_muc", [MON[m][0] for m in g.index])
    g["ty_trong"] = (g.doanh_thu / g.doanh_thu.sum() * 100).round(1)
    g = g.reset_index()
    g.columns = ["Tên món", "Danh mục", "Số lượng bán", "Doanh thu", "Lợi nhuận", "Tỷ trọng (%)"]
    for cot, ten, d, mau in zip(st.columns(2), ["Top 5 bán chạy", "Top 5 bán chậm"],
                                [g.nlargest(5, "Số lượng bán"), g.nsmallest(5, "Số lượng bán")],
                                [DO, VANG]):
        with cot:
            st.subheader(ten)
            fig = px.bar(d, x="Số lượng bán", y="Tên món", orientation="h",
                         color_discrete_sequence=[mau])
            fig.update_yaxes(autorange="reversed")
            ve(fig, 250)
    a, b, c = st.columns(3)
    tim = a.text_input("Tìm món")
    dm = b.selectbox("Danh mục", ["Tất cả danh mục", "Mỳ", "Topping", "Đồ uống", "Món phụ", "Combo"])
    sap = c.selectbox("Sắp xếp giảm dần theo", ["Số lượng bán", "Doanh thu", "Lợi nhuận"])
    xuat = g[g["Tên món"].str.contains(tim, case=False, regex=False)]
    if dm != "Tất cả danh mục":
        xuat = xuat[xuat["Danh mục"] == dm]
    xuat = xuat.sort_values(sap, ascending=False)
    if xuat.empty:
        st.info("Không tìm thấy kết quả phù hợp")
    else:
        bang(phan_trang(xuat, "trang_mon"), ["Doanh thu", "Lợi nhuận"])

elif tab == "Hóa đơn":
    tim = st.text_input("Tìm theo mã hóa đơn")
    g = df.groupby(["ma", "thoi_gian", "kenh", "thanh_toan"], as_index=False).doanh_thu.sum()
    g = g[g.ma.str.contains(tim, case=False, regex=False)].sort_values("thoi_gian", ascending=False)
    if g.empty:
        st.info("Không tìm thấy kết quả phù hợp")
    else:
        xuat = g.copy()
        xuat["thoi_gian"] = xuat.thoi_gian.dt.strftime("%d/%m/%Y %H:%M")
        xuat.columns = ["Mã HĐ", "Thời gian", "Kênh bán", "Thanh toán", "Tổng tiền"]
        trang = phan_trang(xuat, "trang_hd")
        st.caption("Chọn một dòng ở ô bên trái rồi bấm Xem.")
        chon = bang(trang, ["Tổng tiền"], on_select="rerun", selection_mode="single-row",
                    key=f"hd_{trang.iloc[0, 0]}")
        dong = chon.selection.rows
        if st.button("Xem", type="primary", disabled=not dong):
            chi_tiet(df[df.ma == trang.iloc[dong[0]]["Mã HĐ"]])

else:
    k = df[df.khuyen_mai.notna()]
    a, b, c = st.columns(3)
    a.metric("Số đơn có khuyến mãi", f"{k.ma.nunique():,}", border=True)
    b.metric("Tổng tiền đã giảm", tien(k.tien_giam.sum()), border=True)
    c.metric("Doanh thu từ đơn có khuyến mãi",
             tien(df[df.ma.isin(k.ma)].doanh_thu.sum()), border=True)
    rows = []
    for ten, d in k.groupby("khuyen_mai"):
        loai, tt = KM[ten]
        rows.append([ten, loai, d.ma.nunique(), d.tien_giam.sum(),
                     df[df.ma.isin(d.ma)].doanh_thu.sum(), tt])
    xuat = pd.DataFrame(rows, columns=["Chương trình", "Loại", "Số lượt dùng",
                                       "Tiền đã giảm", "Doanh thu mang lại", "Trạng thái"])
    bang(xuat, ["Tiền đã giảm", "Doanh thu mang lại"])

# Nội dung nút Xuất file (lấy đúng tab và bộ lọc đang chọn)
with o_xuat:
    ten_tab = {"Doanh thu": "doanh-thu", "Món ăn": "mon-an",
               "Hóa đơn": "hoa-don", "Khuyến mãi": "khuyen-mai"}[tab]
    ten_file = f"bao-cao-{ten_tab}_{tu:%d-%m}_{den:%d-%m}"
    if xuat.empty:
        st.button("Không có dữ liệu để xuất", disabled=True)
    else:
        st.download_button("Excel (.xlsx)", xuat_excel(xuat), f"{ten_file}.xlsx")
        pdf = xuat_pdf(xuat, f"Báo cáo {tab.lower()} {tu:%d/%m/%Y} - {den:%d/%m/%Y}")
        if pdf:
            st.download_button("PDF", pdf, f"{ten_file}.pdf", "application/pdf")