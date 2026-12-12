import streamlit as st
import pandas as pd
import csv
import os
from datetime import datetime

#Nama file csv
f_brg = "data_barang.csv"
f_transaksi = "riwayat_transaksi.csv"

#Baca data barang
def muat_brg():
    with open(f_brg, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        return [
            [
                row["Kode"],
                row["Nama"],
                int(row["Harga"]),
                int(row["Stok"])]
            for row in reader
        ]

#Simpan data barang
def simpan_brg(data):
    with open(f_brg, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["Kode", "Nama", "Harga", "Stok"])
        writer.writerows(data)

#Baca riwayat transaksi
def muat_transaksi():
    with open(f_transaksi, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        data = list(reader)

        for item in data:
            item["Harga"] = int(item["Harga"])
            item["Jumlah"] = int(item["Jumlah"])
            item["Subtotal"] = int(item["Subtotal"])

        return data

#Simpan riwayat transaksi
def simpan_transaksi(data):
    with open(f_transaksi, "w", newline="", encoding="utf-8") as file:
        kolom = [
            "ID Transaksi", "Tanggal", "Kode",
            "Nama", "Harga", "Jumlah", "Subtotal"
        ]

        writer = csv.DictWriter(file, fieldnames=kolom)
        writer.writeheader()
        writer.writerows(data)

#===============================
# CONFIGURASI APLIKASI
#===============================
st.set_page_config(
    page_title="Manajemen stok ATK",
    page_icon="📦",
    layout="wide",
)

# DATA BARANG
if not os.path.exists(f_brg):
    data_awal = [
        ['B01', 'Buku Tulis', 5000, 15],
        ['B02', 'Pensil', 2500, 15],
        ['B03', 'Pulpen', 3000, 15],
        ['B04', 'Penghapus', 3000, 15],
    ]
    simpan_brg(data_awal)

if not os.path.exists(f_transaksi):
    simpan_transaksi([])

if "daftar_barang" not in st.session_state:
    st.session_state.daftar_barang = muat_brg()

if "riwayat_transaksi" not in st.session_state:
    st.session_state.riwayat_transaksi = muat_transaksi()

if "keranjang" not in st.session_state:
    st.session_state.keranjang = []

daftar_barang = st.session_state.daftar_barang
riwayat_transaksi = st.session_state.riwayat_transaksi
keranjang = st.session_state.keranjang

#===============================
# FUNGSI LIHAT BARANG
#===============================
def lihat_barang():

    st.subheader("Daftar Barang")

    if len(daftar_barang) == 0:
        st.warning("Barang Kosong")
        return

    daf_bar = []
    for barang in daftar_barang:
        daf_bar.append({
            'Kode': barang[0],
            'Nama': barang[1],
            'Harga': barang[2],
            'Stok': barang[3],
            })
    
    dk = pd.DataFrame(daf_bar)

    st.dataframe(
        dk,
        use_container_width=True,
        hide_index=True
    )

#===============================
# FUNGSI TAMBAH BARANG
#===============================

def tambah_barang():
    st.subheader("Tambah Barang")
    st.write("Tambahkan data barang baru")

    with st.form("form_tambah_barang"):
        kode = st.text_input("Masukkan kode barang")
        nama = st.text_input("Masukkan nama barang")
        harga = st.number_input(
            "Masukkan harga barang",
            min_value=1,
            step=1
            )
        stok = st.number_input(
            "Masukkan jumlah stok",
            min_value=1,
            step=1
            )

        tombol = st.form_submit_button("Simpan")

        if tombol:
            kode_ditemukan = False

            for barang in daftar_barang:
                if barang[0] == kode:
                    kode_ditemukan = True
                    break

            if kode == "" or nama.strip() == "":
                st.error("KODE DAN NAMA BARANG HARUS DIISI!!")

            elif kode_ditemukan:
                st.error("Kode barang sudah ada")

            elif harga <= 0 or stok <= 0:
                st.error("Harga atau stok tidak valid")

            else:
                daftar_barang.append([
                    kode,
                    nama,
                    int(harga),
                    int(stok)
                ])
                simpan_brg(daftar_barang)

                st.success("Barang berhasil ditambahkan")
                


#===============================
# FUNGSI TAMBAH STOK
#===============================

def tambah_stok():
    st.subheader("Tambah Stok")

    kode = st.selectbox(
        "Pilih kode barang",
        [barang[0] for barang in daftar_barang]
        )
    
    if len(daftar_barang) == 0:
        st.warning("Stok Barang Habis")
        return


    with st.form("form_tambah_stok"):

        barang_ditemukan = None

        for barang in daftar_barang:
            if barang[0] == kode:
                barang_ditemukan = barang
                break

        st.write("Nama Barang: ", barang_ditemukan[1])
        st.write("Stok Saat ini: ", barang_ditemukan[3])

        jumlah = st.number_input(
            "Masukkan Jumlah Stok",
            min_value=1,
            step=1
            )

        tombol = st.form_submit_button("Tambahkan")

        if tombol:

            if jumlah <= 0:
                st.error("jumlah tidak valid")

            else:
                barang_ditemukan[3] += int(jumlah)
                simpan_brg(daftar_barang)
                st.success("Stok berhasil ditambahkan")
                st.write(
                    "Stok Terkini: ",
                    barang_ditemukan[3]
                )

#===============================
# FUNGSI CARI BARANG
#===============================
def cari_barang():
    st.subheader("Pencarian Barang")

    cari = st.text_input("Masukkan kode atau nama barang")

    tombol = st.button("Cari")
    
    if tombol:
        barang_ditemukan = []

        for barang in daftar_barang:
            if (cari in barang[0] or cari in barang[1]):
                barang_ditemukan.append({
                    "Kode":barang[0],
                    "Nama":barang[1],
                    "Harga":barang[2],
                    "Stok":barang[3]
                })

        if barang_ditemukan:
            st.success("Barang berhasil ditemukan")

            data = pd.DataFrame(barang_ditemukan)
            st.dataframe(
                data,
                hide_index=True
                )

        else:
            st.warning("Barang tidak ditemukan")

#===============================
# TRANSAKSI PENJUALAN
#===============================

def transaksi_penjualan():
    st.subheader("Transaksi Penjualan")

    if len(daftar_barang) == 0:
        st.warning("Barang belum tersedia")
        return
    
#BAGIAN PILIH BARANG
    st.write("Pilih barang")

    kode = st.selectbox(
        "pilih kode barang",
        [barang[0] for barang in daftar_barang]
        )

    with st.form("form_transaksi_penjualan"):
        

        #cari barang berdasarkan kode
        barang_ditemukan = None

        for barang in daftar_barang:
            if barang[0] == kode:
                barang_ditemukan = barang
                break 

        st.write("Nama: ", barang_ditemukan[1])
        st.write("Harga: ", barang_ditemukan[2])
        st.write("Stok: ", barang_ditemukan[3])

        jumlah = st.number_input(
            "Masukkan jumlah pembelian: ",
            min_value=1,
            step=1
            )

        tombol_tambah = st.form_submit_button("Tambah ke keranjang")

        if tombol_tambah:
            jumlah_dikeranjang = 0

            for item in keranjang:
                if item["Kode"] == kode:
                    jumlah_dikeranjang += item["Jumlah"]

            if jumlah + jumlah_dikeranjang > barang_ditemukan[3]:
                st.error("Stok tidak mencukupi!")
                
            else:
                barang_ada = False

                for item in keranjang:
                    if item["Kode"] == kode:
                        item["Jumlah"] += int(jumlah)
                        item["Subtotal"] = (
                            item["Harga"] * item["Jumlah"]
                            )
                        barang_ada = True
                        break

            #Jika blom ada barang di keranjang, tambah barang baru
                if not barang_ada:
                    keranjang.append({
                        "Kode":kode,
                        "Nama":barang_ditemukan[1],
                        "Harga":barang_ditemukan[2],
                        "Jumlah":int(jumlah),
                        "Subtotal":barang_ditemukan[2] * int(jumlah)
                        })
                
                st.success("Produk berhasil ditambahkan!")

#TAMPILAN KERANJANG
    st.write("🛒 Keranjang")
    if len(keranjang) > 0:
        df = pd.DataFrame(keranjang)
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
            )

    #Hitung total pembayaran

        total = 0

        for item in keranjang:
            total += item["Subtotal"]

        st.subheader(f"Total Pembayaran: Rp {total:,}")

        if st.button("Selesaikan transaksi"):
            stok_cukup = True
            for item in keranjang:
                for barang in daftar_barang:
                    if barang[0] == item["Kode"]:
                        if item["Jumlah"] > barang[3]:
                            stok_cukup = False
                        break

            if not stok_cukup:
                st.error("Stok barang tidak cukup")

            else:
                #Buat nomor dan waktu transaksi
                id_transaksi = datetime.now().strftime("%Y%m%d%H%M%S")
                tanggal = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

                #Mengurangi stok dan simpan riwayat
                for item in keranjang:
                    for barang in daftar_barang:
                        if barang[0] == item["Kode"]:
                            barang[3] -= item["Jumlah"]
                            break

                    riwayat_transaksi.append({
                        "ID Transaksi": id_transaksi,
                        "Tanggal": tanggal,
                        "Kode": item["Kode"],
                        "Nama": item["Nama"],
                        "Harga": item["Harga"],
                        "Jumlah": item["Jumlah"],
                        "Subtotal": item["Subtotal"]
                        })

                #Kosongin keranjang
                simpan_brg(daftar_barang)
                simpan_transaksi(riwayat_transaksi)
                keranjang.clear()
                st.success("Transaksi Berhasil")
                st.rerun()
    else:
        st.info("Keranjang belanja kosong")
    
#===============================
# LAPORAN PENJUALAN
#===============================
def laporan_penjualan():
    st.subheader("LAPORAN PENJUALAN")

    if len(riwayat_transaksi) == 0:
        st.info("Belum ada transaksi.")
        return

    df = pd.DataFrame(riwayat_transaksi)
    st.dataframe(df)

    total_pendapatan = 0
    total_barang_terjual = 0

    for item in riwayat_transaksi:
        total_pendapatan += item["Subtotal"]
        total_barang_terjual += item["Jumlah"]

    st.write("Ringkasan Penjualan")

    kolom1,kolom2 = st.columns(2)

    with kolom1:
        st.metric(
            "Total Pendapatan",
            f"Rp {total_pendapatan:,}"
        )

    with kolom2:
        st.metric(
            "Total Barang Terjual",
            total_barang_terjual
        )

#===============================
# MENU UTAMA
#===============================
st.sidebar.title("Managemen Stok Barang")
menu = st.sidebar.radio(
    "Pilih Menu: ",
    [
        "Dashboard",
        "Lihat Daftar Barang",
        "Tambah Barang",
        "Tambah Stok",
        "Cari Barang",
        "Transaksi Penjualan",
        "Laporan Penjualan"
    ]
)

#===============================
# Halaman
#===============================
st.title("Managemen Stok Barang")
st.divider()

if menu == "Dashboard":
    st.subheader("Dashboard")
    st.write("Selamat Datang")

    kolom1, kolom2 = st.columns(2)

    with kolom1:
        st.metric(
            "Total Jenis Barang",
            len(daftar_barang)
        )

    with kolom2:
        total_stok = sum(
            barang[3] for barang in daftar_barang
        )

        st.metric(
            "Total Stok Barang",
            total_stok
        )

elif menu == "Lihat Daftar Barang":

    lihat_barang()

elif menu == "Tambah Barang":
    tambah_barang()

elif menu == "Tambah Stok":
    tambah_stok()

elif menu == "Cari Barang":
    cari_barang()


elif menu == "Transaksi Penjualan":
    transaksi_penjualan()


elif menu == "Laporan Penjualan":
    laporan_penjualan()
    