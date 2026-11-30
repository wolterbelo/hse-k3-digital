"""
Data master K3 yang dipakai migrasi 0002 dan seed_demo:
jenis limbah B3 umum, template checklist berbasis peraturan, dan contoh teks kebijakan K3.
"""

LIMBAH = [
    ("B105d", "Minyak pelumas bekas (oli bekas)", "2", "liter"),
    ("B104d", "Kemasan bekas B3", "2", "kg"),
    ("B110d", "Kain majun bekas terkontaminasi", "2", "kg"),
    ("B107d", "Lampu TL bekas", "2", "pcs"),
    ("A102d", "Aki / baterai bekas", "1", "kg"),
]

TEMPLATES = [
    ("Pemeriksaan APAR 6 Bulanan (Permenakertrans 04/1980 Ps. 12)", "APAR", [
        "Berisi media pemadam & tekanan sesuai (jarum di zona hijau / berat sesuai)",
        "Segel, pin pengaman & mekanisme penusuk / cartridge dalam keadaan baik",
        "Badan tabung, handle & label baik (tidak berkarat, penyok, atau pudar)",
        "Nozzle tidak tersumbat dan selang tidak retak",
        "APAR CO2: berat tidak berkurang 10% atau lebih dari berat isi",
        "Puncak APAR paling tinggi 1,2 m dari lantai",
        "Tanda pemasangan (segitiga merah) terpasang di atas APAR",
        "Jarak antar APAR / kelompok APAR paling jauh 15 m",
        "Akses ke APAR tidak terhalang",
        "Kartu / label pemeriksaan terisi",
    ]),
    ("Pemeriksaan APAR 12 Bulanan (Permenakertrans 04/1980 Ps. 13)", "APAR", [
        "Isi tabung sesuai ketentuan",
        "Pipa pancar dan saringan tidak tersumbat",
        "Ulir kepala dan paking dalam keadaan baik",
        "Tidak ada karat pada bagian dalam tabung",
        "Tabung gas / cartridge terisi penuh",
    ]),
    ("Kotak P3K (Permenakertrans 15/2008)", "P3K", [
        "Kotak P3K tersedia, mudah dilihat dan dijangkau",
        "Isi kotak sesuai daftar isi untuk jumlah pekerja",
        "Tidak ada isi yang kedaluwarsa atau rusak",
        "Daftar isi & buku catatan pemakaian tersedia",
        "Petugas P3K tersedia di setiap shift / area",
        "Tanda / penunjuk lokasi P3K terpasang",
    ]),
    ("Instalasi Listrik (Permenaker 12/2015)", "LISTRIK", [
        "Panel tertutup, terkunci, dan berlabel tanda bahaya listrik",
        "Area depan panel bebas dari barang",
        "Grounding / pembumian terpasang",
        "Kabel tidak terkelupas, tidak melintang di jalur jalan",
        "Tidak ada sambungan sementara / stop kontak bertumpuk",
        "Pengaman (MCB / ELCB) sesuai beban dan berfungsi",
        "Hasil riksa uji instalasi listrik masih berlaku",
    ]),
    ("Forklift / Pesawat Angkat Angkut - Harian", "ALAT_BERAT", [
        "Rem kaki & rem tangan berfungsi",
        "Klakson, lampu & alarm mundur berfungsi",
        "Garpu, rantai & mast tidak retak / aus berlebihan",
        "Tidak ada kebocoran oli hidrolik / bahan bakar",
        "Kondisi ban baik",
        "Sabuk pengaman tersedia dan dipakai",
        "Operator memiliki SIO yang masih berlaku",
        "Hasil riksa uji pesawat angkat angkut masih berlaku",
    ]),
    ("Perancah (Scaffolding)", "PERANCAH", [
        "Base plate & papan alas terpasang di tanah / lantai yang kuat",
        "Bracing / pengaku lengkap dan terkunci",
        "Lantai kerja penuh dan terikat",
        "Pagar pengaman (guardrail) & toe board terpasang",
        "Akses tangga aman",
        "Tag status perancah terpasang (layak / tidak layak pakai)",
        "Tidak ada komponen rusak, bengkok, atau berkarat",
    ]),
]

KEBIJAKAN = (
    "Manajemen dan seluruh karyawan berkomitmen untuk:\n"
    "1. Mematuhi peraturan perundang-undangan K3 dan persyaratan lain yang berlaku.\n"
    "2. Melakukan identifikasi bahaya, penilaian, dan pengendalian risiko pada setiap kegiatan.\n"
    "3. Mencegah kecelakaan kerja, penyakit akibat kerja, kebakaran, dan pencemaran lingkungan.\n"
    "4. Menyediakan sumber daya, pelatihan, dan alat pelindung diri yang memadai.\n"
    "5. Melibatkan dan berkonsultasi dengan pekerja melalui P2K3.\n"
    "6. Meningkatkan kinerja K3 secara berkelanjutan melalui pemantauan, audit, dan tinjauan manajemen.\n"
    "Kebijakan ini dikomunikasikan kepada seluruh pekerja, kontraktor, dan tamu, serta ditinjau secara berkala."
)


def isi_master(WasteType, Tpl, Profile):
    for kode, nama, kat, satuan in LIMBAH:
        WasteType.objects.get_or_create(kode=kode, defaults=dict(nama=nama, kategori=kat, satuan=satuan,
                                                                 masa_simpan_hari=90))
    for nama, tipe, items in TEMPLATES:
        Tpl.objects.get_or_create(nama=nama, defaults=dict(tipe=tipe, items=[{"item": i} for i in items]))
    if not Profile.objects.exists():
        Profile.objects.create(kebijakan_k3=KEBIJAKAN)
