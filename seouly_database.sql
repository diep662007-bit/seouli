
notepat seouly_database.sql

[200~USE SEOULI;
GO

-- Xóa bảng theo đúng thứ tự khóa ngoại (nếu chạy lại)
IF OBJECT_ID('dbo.DINH_MUC_MON', 'U') IS NOT NULL DROP TABLE dbo.DINH_MUC_MON;
IF OBJECT_ID('dbo.NGUYEN_LIEU', 'U') IS NOT NULL DROP TABLE dbo.NGUYEN_LIEU;
IF OBJECT_ID('dbo.HOA_DON', 'U') IS NOT NULL DROP TABLE dbo.HOA_DON;
IF OBJECT_ID('dbo.CHI_TIET_DON_HANG', 'U') IS NOT NULL DROP TABLE dbo.CHI_TIET_DON_HANG;
IF OBJECT_ID('dbo.DON_HANG', 'U') IS NOT NULL DROP TABLE dbo.DON_HANG;
IF OBJECT_ID('dbo.KHACH_HANG', 'U') IS NOT NULL DROP TABLE dbo.KHACH_HANG;
IF OBJECT_ID('dbo.NHAN_VIEN', 'U') IS NOT NULL DROP TABLE dbo.NHAN_VIEN;
IF OBJECT_ID('dbo.CAP_DO_CAY', 'U') IS NOT NULL DROP TABLE dbo.CAP_DO_CAY;
IF OBJECT_ID('dbo.MON_AN', 'U') IS NOT NULL DROP TABLE dbo.MON_AN;
IF OBJECT_ID('dbo.DANH_MUC', 'U') IS NOT NULL DROP TABLE dbo.DANH_MUC;
IF OBJECT_ID('dbo.BAN_AN', 'U') IS NOT NULL DROP TABLE dbo.BAN_AN;
GO

-- 1. Bàn ăn
CREATE TABLE dbo.BAN_AN (
    ban_id INT IDENTITY(1,1) PRIMARY KEY,
    so_ban NVARCHAR(20) NOT NULL UNIQUE,
    khu_vuc NVARCHAR(50) NOT NULL DEFAULT N'Tang 1',
    suc_chua INT NOT NULL DEFAULT 4,
    trang_thai NVARCHAR(20) NOT NULL DEFAULT N'Trong',
    CONSTRAINT chk_ban_suc_chua CHECK (suc_chua > 0),
    CONSTRAINT chk_ban_trang_thai CHECK (trang_thai IN (N'Trong', N'DangPhucVu', N'DatTruoc'))
);

-- 2. Danh mục món
CREATE TABLE dbo.DANH_MUC (
    danh_muc_id INT IDENTITY(1,1) PRIMARY KEY,
    ten_danh_muc NVARCHAR(100) NOT NULL UNIQUE,
    mo_ta NVARCHAR(255) NULL
);

-- 3. Món ăn / Đồ uống
CREATE TABLE dbo.MON_AN (
    mon_id INT IDENTITY(1,1) PRIMARY KEY,
    danh_muc_id INT NOT NULL,
    ten_mon NVARCHAR(120) NOT NULL UNIQUE,
    gia_ban DECIMAL(12, 2) NOT NULL,
    co_cap_do_cay BIT NOT NULL DEFAULT 0,
    trang_thai NVARCHAR(20) NOT NULL DEFAULT N'ConHang',
    CONSTRAINT chk_mon_gia_ban CHECK (gia_ban >= 0),
    CONSTRAINT chk_mon_trang_thai CHECK (trang_thai IN (N'ConHang', N'HetMon', N'NgungBan')),
    CONSTRAINT fk_mon_danh_muc FOREIGN KEY (danh_muc_id) REFERENCES dbo.DANH_MUC(danh_muc_id)
);

-- 4. Cấp độ cay (cấp 0 - cấp 7)
CREATE TABLE dbo.CAP_DO_CAY (
    cap_do_id INT IDENTITY(1,1) PRIMARY KEY,
    ma_cap_do NVARCHAR(20) NOT NULL UNIQUE,
    ten_cap_do NVARCHAR(50) NOT NULL,
    phu_phi DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    mo_ta NVARCHAR(255) NULL,
    CONSTRAINT chk_cap_do_phu_phi CHECK (phu_phi >= 0)
);

-- 5. Nhân viên
CREATE TABLE dbo.NHAN_VIEN (
    nhan_vien_id INT IDENTITY(1,1) PRIMARY KEY,
    ma_nv NVARCHAR(20) NOT NULL UNIQUE,
    ho_ten NVARCHAR(100) NOT NULL,
    so_dien_thoai NVARCHAR(15) NULL UNIQUE,
    chuc_vu NVARCHAR(20) NOT NULL,
    ten_dang_nhap NVARCHAR(50) NOT NULL UNIQUE,
    mat_khau_hash NVARCHAR(255) NOT NULL,
    dang_lam_viec BIT NOT NULL DEFAULT 1,
    CONSTRAINT chk_nv_chuc_vu CHECK (chuc_vu IN (N'PhucVu', N'ThuNgan', N'Bep', N'QuanLy'))
);

-- 6. Khách hàng
CREATE TABLE dbo.KHACH_HANG (
    khach_hang_id INT IDENTITY(1,1) PRIMARY KEY,
    ho_ten NVARCHAR(100) NOT NULL,
    so_dien_thoai NVARCHAR(15) NULL UNIQUE,
    diem_tich_luy INT NOT NULL DEFAULT 0,
    ngay_tao DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    CONSTRAINT chk_kh_diem CHECK (diem_tich_luy >= 0)
);

-- 7. Đơn hàng
CREATE TABLE dbo.DON_HANG (
    don_hang_id INT IDENTITY(1,1) PRIMARY KEY,
    ma_don NVARCHAR(30) NOT NULL UNIQUE,
    loai_don NVARCHAR(20) NOT NULL DEFAULT N'TaiQuan',
    ban_id INT NULL,
    nhan_vien_id INT NOT NULL,
    khach_hang_id INT NULL,
    thoi_gian_tao DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    trang_thai NVARCHAR(20) NOT NULL DEFAULT N'DangXuLy',
    ghi_chu NVARCHAR(255) NULL,
    CONSTRAINT chk_don_loai CHECK (loai_don IN (N'TaiQuan', N'MangVe', N'GiaoHang')),
    CONSTRAINT chk_don_trang_thai CHECK (trang_thai IN (N'DangXuLy', N'DaThanhToan', N'DaHuy')),
    CONSTRAINT fk_don_ban FOREIGN KEY (ban_id) REFERENCES dbo.BAN_AN(ban_id),
    CONSTRAINT fk_don_nv FOREIGN KEY (nhan_vien_id) REFERENCES dbo.NHAN_VIEN(nhan_vien_id),
    CONSTRAINT fk_don_kh FOREIGN KEY (khach_hang_id) REFERENCES dbo.KHACH_HANG(khach_hang_id)
);

-- 8. Chi tiết đơn hàng
CREATE TABLE dbo.CHI_TIET_DON_HANG (
    chi_tiet_id INT IDENTITY(1,1) PRIMARY KEY,
    don_hang_id INT NOT NULL,
    mon_id INT NOT NULL,
    cap_do_id INT NULL,
    so_luong INT NOT NULL,
    don_gia DECIMAL(12, 2) NOT NULL,
    ghi_chu_mon NVARCHAR(255) NULL,
    trang_thai_bep NVARCHAR(20) NOT NULL DEFAULT N'ChoCheBien',
    CONSTRAINT chk_ct_so_luong CHECK (so_luong > 0),
    CONSTRAINT chk_ct_don_gia CHECK (don_gia >= 0),
    CONSTRAINT chk_ct_trang_thai_bep CHECK (trang_thai_bep IN (N'ChoCheBien', N'DangNau', N'DaRaMon', N'HuyMon')),
    CONSTRAINT fk_ct_don FOREIGN KEY (don_hang_id) REFERENCES dbo.DON_HANG(don_hang_id) ON DELETE CASCADE,
    CONSTRAINT fk_ct_mon FOREIGN KEY (mon_id) REFERENCES dbo.MON_AN(mon_id),
    CONSTRAINT fk_ct_cap_do FOREIGN KEY (cap_do_id) REFERENCES dbo.CAP_DO_CAY(cap_do_id)
);

-- 9. Hóa đơn
CREATE TABLE dbo.HOA_DON (
    hoa_don_id INT IDENTITY(1,1) PRIMARY KEY,
    ma_hoa_don NVARCHAR(30) NOT NULL UNIQUE,
    don_hang_id INT NOT NULL UNIQUE,
    thu_ngan_id INT NOT NULL,
    tong_tien_hang DECIMAL(12, 2) NOT NULL,
    giam_gia DECIMAL(12, 2) NOT NULL DEFAULT 0.00,
    thanh_tien DECIMAL(12, 2) NOT NULL,
    phuong_thuc_tt NVARCHAR(20) NOT NULL DEFAULT N'TienMat',
    thoi_gian_tt DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    CONSTRAINT chk_hd_tong_tien CHECK (tong_tien_hang >= 0),
    CONSTRAINT chk_hd_giam_gia CHECK (giam_gia >= 0),
    CONSTRAINT chk_hd_thanh_tien CHECK (thanh_tien >= 0),
    CONSTRAINT chk_hd_pttt CHECK (phuong_thuc_tt IN (N'TienMat', N'ChuyenKhoan', N'ViDienTu')),
    CONSTRAINT fk_hd_don FOREIGN KEY (don_hang_id) REFERENCES dbo.DON_HANG(don_hang_id),
    CONSTRAINT fk_hd_thu_ngan FOREIGN KEY (thu_ngan_id) REFERENCES dbo.NHAN_VIEN(nhan_vien_id)
);

-- 10. Nguyên liệu & Định mức món
CREATE TABLE dbo.NGUYEN_LIEU (
    nguyen_lieu_id INT IDENTITY(1,1) PRIMARY KEY,
    ten_nguyen_lieu NVARCHAR(100) NOT NULL UNIQUE,
    don_vi_tinh NVARCHAR(20) NOT NULL,
    ton_kho DECIMAL(12, 3) NOT NULL DEFAULT 0.000,
    nguong_canh_bao DECIMAL(12, 3) NOT NULL DEFAULT 0.000,
    CONSTRAINT chk_nl_ton_kho CHECK (ton_kho >= 0),
    CONSTRAINT chk_nl_nguong CHECK (nguong_canh_bao >= 0)
);

CREATE TABLE dbo.DINH_MUC_MON (
    mon_id INT NOT NULL,
    nguyen_lieu_id INT NOT NULL,
    so_luong_can DECIMAL(12, 3) NOT NULL,
    PRIMARY KEY (mon_id, nguyen_lieu_id),
    CONSTRAINT chk_dm_so_luong CHECK (so_luong_can > 0),
    CONSTRAINT fk_dm_mon FOREIGN KEY (mon_id) REFERENCES dbo.MON_AN(mon_id) ON DELETE CASCADE,
    CONSTRAINT fk_dm_nl FOREIGN KEY (nguyen_lieu_id) REFERENCES dbo.NGUYEN_LIEU(nguyen_lieu_id)
);
GO~
