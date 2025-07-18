# Kişisel Veri Maskeleme Aracı

Bu proje, metin, PDF ve DOCX dosyalarındaki kişisel verileri (TCKN, IBAN, telefon numarası, e-posta) tespit edip maskelemek için geliştirilmiş bir masaüstü uygulamasıdır.

## Özellikler

- **Geniş Dosya Desteği:** TXT, PDF ve DOCX formatındaki dosyaları işleyebilir.
- **Kapsamlı Veri Tespiti:** TC Kimlik Numarası, IBAN, telefon numarası ve e-posta adreslerini tanır.
- **Esnek Maskeleme:** Metin tabanlı dosyalar için karakter değiştirme, PDF'ler için ise karartma (redaction) yöntemini kullanır.
- **Kullanıcı Dostu Arayüz:** Basit ve anlaşılır bir arayüze sahiptir.
- **Detaylı Raporlama:** Maskelenen veriler hakkında ayrıntılı bir rapor sunar.

## Kurulum

1.  **Proje Dosyalarını İndirin:**
    Bu repoyu klonlayın veya ZIP olarak indirin.

2.  **Gerekli Kütüphaneleri Yükleyin:**
    Terminal veya komut istemcisini proje dizininde açın ve aşağıdaki komutu çalıştırın:
    ```bash
    pip install -r requirements.txt
    ```

## Kullanım

Uygulamayı başlatmak için terminalde aşağıdaki komutu çalıştırın:

```bash
python data_masker.py
```

1.  **Dosya Seçin:** "Gözat" butonuna tıklayarak maskelemek istediğiniz dosyayı seçin.
2.  **Veri Türlerini Seçin:** Maskelemek istediğiniz veri türlerini (TCKN, IBAN vb.) işaretleyin.
3.  **Çıktı Klasörü Seçin:** "Çıktı Klasörü Seç" butonu ile maskelenmiş dosyanın kaydedileceği yeri belirtin.
4.  **Maskeleme İşlemini Başlatın:** "MASKELE" butonuna tıklayarak işlemi başlatın.

İşlem tamamlandığında, sonuçla ilgili bir bilgilendirme mesajı ve durum panelinde detaylı bir rapor gösterilecektir.

## İletişim
- ai@iletisim.gov.tr
- demirmuhammedesat@gmail.com