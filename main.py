import os
import tkinter as tk
from tkinter import messagebox, ttk
from dotenv import load_dotenv
import requests

# .env dosyasındaki gizli değişkenleri yüklüyoruz
load_dotenv()
API_KEY = os.getenv("COLLECTAPI_KEY")


def turkce_upper(metin):
    """Küçük 'i' harfini doğru şekilde büyük 'İ' yapan Türkçe büyütme fonksiyonu."""
    char_map = str.maketrans("iı", "İI")
    return metin.translate(char_map).upper()


def vakitleri_getir():
    if not API_KEY:
        messagebox.showerror(
            "Hata",
            ".env dosyası bulunamadı veya COLLECTAPI_KEY tanımlanmamış!",
        )
        return

    sehir_secilen = sehir_kutusu.get().strip()

    if not sehir_secilen or sehir_secilen == "Şehir Seçiniz":
        messagebox.showwarning("Uyarı", "Lütfen listeden bir şehir seçin!")
        return

    # Türkçe karakterleri API için İngilizce küçük harfe dönüştürüyoruz
    # Sol taraf (13 karakter) <-> Sağ taraf (13 karakter)
    char_map = str.maketrans("çğıöşüÇĞİIÖŞÜ", "cgiosucgiiosu")
    sehir_api = sehir_secilen.translate(char_map).lower()

    url = f"https://api.collectapi.com/pray/all?city={sehir_api}"
    headers = {"content-type": "application/json", "authorization": API_KEY}

    try:
        response = requests.get(url, headers=headers)

        if response.status_code == 200:
            json_data = response.json()

            if json_data.get("success"):
                sonuc_text.config(state="normal")
                sonuc_text.delete("1.0", tk.END)

                # API yanıtından namaz vakitleri listesini alıyoruz
                vakitler = json_data.get("result", [])
                sehir_baslik = turkce_upper(sehir_secilen)

                sonuc_text.insert(
                    tk.END, f"\n   {sehir_baslik} NAMAZ VAKİTLERİ\n\n"
                )
                for vakit in vakitler:
                    sonuc_text.insert(
                        tk.END, f"   {vakit['vakit']}: {vakit['saat']}\n"
                    )

                sonuc_text.config(state="disabled")
            else:
                messagebox.showerror(
                    "Hata", "Veri alınamadı. Şehir adını kontrol edin."
                )
        else:
            messagebox.showerror(
                "API Hatası",
                f"Sunucu yanıt vermedi (HTTP {response.status_code}).\nAPI servisinde geçici bir sorun olabilir.",
            )

    except Exception as e:
        messagebox.showerror("Hata", f"Bağlantı hatası: {e}")


# --- Arayüz Oluşturma ---
root = tk.Tk()
root.title("Namaz Vakitleri")
root.geometry("320x320")

# Şehir Seçim Etiketi
label = tk.Label(root, text="Şehir Seçiniz:", font=("Arial", 12, "bold"))
label.pack(pady=(15, 5))

# Türkiye'nin 81 İli
sehirler = [
    "Adana", "Adıyaman", "Afyonkarahisar", "Ağrı", "Aksaray", "Amasya", "Ankara",
    "Antalya", "Ardahan", "Artvin", "Aydın", "Balıkesir", "Bartın", "Batman",
    "Bayburt", "Bilecik", "Bingöl", "Bitlis", "Bolu", "Burdur", "Bursa",
    "Çanakkale", "Çankırı", "Çorum", "Denizli", "Diyarbakır", "Düzce", "Edirne",
    "Elazığ", "Erzincan", "Erzurum", "Eskişehir", "Gaziantep", "Giresun",
    "Gümüşhane", "Hakkari", "Hatay", "Iğdır", "Isparta", "İstanbul", "İzmir",
    "Kahramanmaraş", "Karabük", "Karaman", "Kars", "Kastamonu", "Kayseri",
    "Kırıkkale", "Kırklareli", "Kırşehir", "Kilis", "Kocaeli", "Konya",
    "Kütahya", "Malatya", "Manisa", "Mardin", "Mersin", "Muğla", "Muş",
    "Nevşehir", "Niğde", "Ordu", "Osmaniye", "Rize", "Sakarya", "Samsun",
    "Siirt", "Sinop", "Sivas", "Şanlıurfa", "Şırnak", "Tekirdağ", "Tokat",
    "Trabzon", "Tunceli", "Uşak", "Van", "Yalova", "Yozgat", "Zonguldak"
]

# Açılır Kutunun (Combobox) Oluşturulması
sehir_kutusu = ttk.Combobox(
    root, values=sehirler, state="readonly", font=("Arial", 12), width=15
)
sehir_kutusu.pack(pady=5)
sehir_kutusu.set("Şehir Seçiniz")

# Buton
style = ttk.Style()
style.configure("TButton", font=("Arial", 12, "bold"))
buton = ttk.Button(root, text="Vakitleri Getir", command=vakitleri_getir)
buton.pack(pady=10)

# Sonuç Metin Alanı
sonuc_text = tk.Text(root, height=10, width=32, font=("Consolas", 12))
sonuc_text.pack(pady=10)

root.mainloop()
