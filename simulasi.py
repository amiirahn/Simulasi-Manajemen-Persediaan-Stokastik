import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Simulasi Inventory Stokastik", layout="wide")

st.title("📦 Simulasi Manajemen Persediaan Stokastik")
st.write("Aplikasi ini menggunakan simulasi Monte Carlo untuk memodelkan fluktuasi stok barang di gudang dengan tingkat permintaan yang acak (berdistribusi Poisson).")

# Sidebar untuk input parameter
st.sidebar.header("Parameter Simulasi")
hari_simulasi = st.sidebar.slider("Jumlah Hari Simulasi", 30, 365, 90)
stok_awal = st.sidebar.number_input("Stok Awal di Gudang", min_value=10, value=100)
rata_permintaan = st.sidebar.number_input("Rata-rata Permintaan Harian (λ)", min_value=1, value=15)
reorder_point = st.sidebar.number_input("Titik Pemesanan Kembali (Reorder Point)", min_value=5, value=30)
order_qty = st.sidebar.number_input("Jumlah Pesanan (Order Quantity)", min_value=10, value=50)
lead_time = st.sidebar.slider("Waktu Pengiriman (Lead Time) dalam hari", 1, 10, 3)

if st.button("Jalankan Simulasi Monte Carlo", type="primary"):
    stok_harian = []
    stok_saat_ini = stok_awal
    pesanan_dalam_perjalanan = False
    hari_kedatangan_pesanan = 0
    total_kekurangan = 0
    
    # Generate permintaan acak dengan Distribusi Poisson
    # P(X=k) = (λ^k * e^-λ) / k!
    permintaan_acak = np.random.poisson(rata_permintaan, hari_simulasi)

    for hari in range(hari_simulasi):
        # Cek apakah ada pesanan yang datang hari ini
        if pesanan_dalam_perjalanan and hari == hari_kedatangan_pesanan:
            stok_saat_ini += order_qty
            pesanan_dalam_perjalanan = False
            
        permintaan_hari_ini = permintaan_acak[hari]
        
        # Penuhi permintaan jika stok cukup, jika tidak catat kekurangan (stockout)
        if stok_saat_ini >= permintaan_hari_ini:
            stok_saat_ini -= permintaan_hari_ini
        else:
            total_kekurangan += (permintaan_hari_ini - stok_saat_ini)
            stok_saat_ini = 0
            
        stok_harian.append(stok_saat_ini)
        
        # Cek apakah perlu memesan barang lagi
        if stok_saat_ini <= reorder_point and not pesanan_dalam_perjalanan:
            pesanan_dalam_perjalanan = True
            hari_kedatangan_pesanan = hari + lead_time

    # Visualisasi
    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(range(1, hari_simulasi + 1), stok_harian, label='Level Stok', color='#2E86C1', linewidth=2)
    ax.axhline(y=reorder_point, color='r', linestyle='--', label='Reorder Point')
    ax.set_title("Fluktuasi Stok Barang Selama Periode Simulasi")
    ax.set_xlabel("Hari ke-")
    ax.set_ylabel("Jumlah Barang")
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    st.pyplot(fig)
    
    # Metrik Hasil
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Hari Simulasi", f"{hari_simulasi} Hari")
    col2.metric("Sisa Stok Akhir", f"{stok_harian[-1]} Unit")
    col3.metric("Total Kekurangan Barang (Stockout)", f"{total_kekurangan} Unit", delta_color="inverse")