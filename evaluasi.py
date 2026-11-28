import rag_langchain as rag

# (pertanyaan, kata yang harus ada di catatan yang terambil)
tes = [
    ("kaos berapa", "Nightfall"),
    ("jaket ukuran M ada?", "Hoodie"),
    ("cara hubungi toko", "Kontak"),
    ("mau tanya ke admin gimana", "Kontak"),
    ("gimana cara belinya", "Cara beli"),
    ("bisa retur ga", "retur"),
        ("yg lengan panjang brp", "Hoodie"),
    ("duit gw bisa balik ga", "retur"),
    ("min mau nanya dong", "Kontak"),
    ("ukuran XL yang masih ada", "Nightfall"),
]

for k in [1, 3]:
    benar = 0
    print(f"\n=== top-{k} ===")
    for tanya, kunci in tes:
        hasil = rag.cari(tanya, k)
        gabung = " ".join(hasil)
        if kunci in gabung:
            benar = benar + 1
        else:
            print("SALAH:", tanya)
    print(f"Skor: {benar} dari {len(tes)}")