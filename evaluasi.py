import rag

tes = [
    ("kaos berapa", "Nightfall"),
    ("jaket ukuran M ada?", "Hoodie"),
    ("cara hubungi toko", "Kontak"),
    ("mau tanya ke admin gimana", "Kontak"),
]

benar = 0
for tanya, kunci in tes:
    hasil = rag.cari(tanya, 1)
    if kunci in hasil[0]:
        benar = benar + 1
        print("BENAR:", tanya)
    else:
        print("SALAH:", tanya)

print(f"Skor: {benar} dari {len(tes)}")
