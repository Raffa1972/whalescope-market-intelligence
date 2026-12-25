# WhaleScope Research Radar

Dari folder repo jalankan `py terminal.py --data-dir "..\solana_whale_tracker"` untuk struktur Windows dengan folder collector di sebelah repo. Ganti path bila perlu. Tanpa opsi itu, server memakai folder repo. Jalankan collector sendiri dari folder lamanya. Jangan salin .env, tracker.db atau wallets.json ke Git. Server lokal hanya membaca data, dan tidak menjalankan order.

Buka http://127.0.0.1:8765/ untuk navigasi terpadu, /market untuk halaman market lama, atau /radar untuk langsung ke ringkasan pool. API /api dan /screen memuat data pantauan privat. Biarkan server di localhost. Gunakan browser pribadi. Jurnal, pembanding listing dan tanda verifikasi disimpan di localStorage per origin. Jika berganti database, periksa ulang tanda verifikasi.

## News & Outlook

RSS CoinDesk, Decrypt dan Cointelegraph dimuat saat halaman dibuka atau disegarkan, cache lima menit. Topik berasal dari kata kunci judul Inggris. Sorotan memilih judul terbaru terkait kebijakan, teknologi atau risiko. Buka sumber dan periksa tanggal. Jumlah berita mengikuti cakupan feed dan bukan ukuran sentimen atau prediksi harga. Narrative Radar menganalisis profil promosi DEX Screener secara terpisah.

## Smart Money

Seluruh tabel trades dibaca setiap kali membuka atau menyegarkan menu. Penilaian terpisah per address dan quote SOL, USDC atau USDT, dengan asumsi timestamp Unix detik, quantity adalah jumlah token dan amount adalah nilai quote positif. Hanya siklus dari saldo nol kembali ke nol per mint yang dihitung. Siklus belum selesai tidak dinilai. Data ganda atau penjualan tanpa saldo memblokir seleksi. Swap dengan quote berbeda pada mint yang sama bisa menghasilkan riwayat tidak lengkap.

Dalam 30 hari terakhir perlu 50 penutupan, win rate minimal 55%, profit factor minimal 1,5, hasil positif setelah asumsi biaya 0,5% tiap sisi, kontribusi satu mint di bawah 40% laba bersih dan penurunan kumulatif laba dari puncak kurang dari 30% laba bersih. Pengamatan pertama minimal 90 hari lalu. Ini filter eksperimental. Periksa drawdown ekuitas aktual di bawah 30%, biaya, posisi terbuka, riwayat dan hubungan insider secara manual. Verifikasi hanya berlaku di browser lokal. Daftar pembelian bersama membutuhkan tiga alamat terpilih pada mint sama dalam 24 jam di 5.000 swap terakhir. Wallet Tracker dan Whale Tracker tetap menyajikan data mentah untuk audit.

Jalankan `python -m unittest test_intelligence` untuk pengujian sintetis offline.
