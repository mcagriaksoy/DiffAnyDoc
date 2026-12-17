# DiffAnyDoc — TODO

## Kurulum & Test Altyapısı

- [ ] **Python 3.13 uyumluluğu (`pyproject.toml`):** `rapidocr-onnxruntime>=1.3` bağımlılığına `; python_version < "3.13"` ortam belirteci eklemek veya ayrı bir `[ocr]` opsiyonel grubu tanımlamak; böylece Python 3.13+ üzerinde `pip install -e ".[web,desktop,dev]"` komutunun tek seferde hatasız çalışmasını sağlamak.
- [ ] **`dev` bağımlılıklarına `httpx` eklenmesi (`pyproject.toml`):** `tests/test_folder.py` ve `tests/test_report.py` içindeki FastAPI `TestClient` testlerinin ekstra kurulum gerektirmeden doğrudan çalışması için `dev` grubuna `httpx` eklemek.

## Yol Haritası (Yeni Özellikler)

- [x] **TASK-21 — Büyük Belge Performansı (Görünür Alan Öncelikli Lazy Sayfa Render):** 200+ sayfalık PDF/DOCX belgelerinde tüm sayfaları aynı anda yüklemek yerine `IntersectionObserver` (`rootMargin: "800px 0px"`) ile görünür alandaki ve yakın komşulardaki sayfaları öncelikli render etmek.
- [x] **TASK-22 — Taşınan Blok Tespiti (Move Detection):** Bir paragraf veya bölüm belgede başka bir konuma taşındığında "silindi + eklendi" yerine "taşındı" (`row.moved`) olarak algılayıp Adwaita vurgu rengiyle işaretlemek.
- [x] **TASK-23 — Sunum Formatları Desteği (`.pptx`, `.odp`):** Slayt metinleri, konuşmacı notları ve slayt etiketleri için saf stdlib tabanlı `PresentationAdapter` ve karşılaştırma desteği.
- [x] **TASK-24 — E-posta & Arşiv Desteği (`.eml`, `.msg`, `.zip`):** E-posta başlıkları, gövde, ek listesi ve arşiv içeriği için saf stdlib tabanlı `EmailArchiveAdapter` desteği.
- [ ] **TASK-25 — Bölüm / Başlık (Outline) Gezintisi:** Uzun belgelerde başlık ağacı üzerinden değişiklik içeren bölümlere hızlı atlama.
- [ ] **TASK-26 — İşaretlenen Alanları (`Mark on page`) PDF Raporuna Aktarma:** Kullanıcının çizdiği kutucuk ve notları resmi PDF raporuna dahil etmek.
- [x] **TASK-27 — Toplu (Batch) Klasör Karşılaştırma Çıktısı:** `/api/compare-directories/csv` uç noktası ile klasör farklarını tek tıkla CSV olarak dışa aktarma desteği.
- [ ] **TASK-28 — macOS Paketleme Desteği (`.app` / `.dmg`):** `tools/build.py` ve CI iş akışına macOS dağıtım hedefi eklemek.
- [ ] **TASK-29 — Karşılaştırma Modları (UI/Düzen vs. Sadece Metin) ve Sayfa Kutusu UI İyileştirmesi:** Sayfa görünümündeki ortak/farklı kutuların daha okunaklı hale getirilmesi ve UI/Düzen ile Sadece Metin (sıra/düzen bağımsız) karşılaştırma modlarının UI tasarımının iyileştirilmesi.
- [ ] **TASK-30 — Opsiyonel Local LLM (Ollama) ile Anlamsal Karşılaştırma:** Kullanıcının bilgisayarında Ollama kuruluysa (`localhost:11434`, ör. `llama3.2:3b` / `qwen2.5:3b` ~2–2.5 GB), kelimeleri farklı ama anlamca eşdeğer cümleleri ve bölümleri tamamen offline olarak eşleştirmek.
- [x] DONE **TASK-31 — Birleşik Varsayılan Görünüm (Sayfa Küçük Resimleri + Yan Yana Sayfa Görünümü + Sağ Metin Farkları Paneli):** Varsayılan görünüm olarak sol şeritte sayfa küçük resimleri (sayfa başı fark sayısı rozetiyle), ortada yan yana sayfa karşılaştırması ve sağda sayfa bazlı gruplanmış etkileşimli Metin Farkları (Changed / Added / Removed + satır birleştirme `→` / `←`) panelini birleştirmek.
- [ ] **TASK-32 — `Bilge-1B-base` Üzerinde DiffAnyDoc'a Özel Türkçe Belge Fark Modeli (LoRA Fine-Tune):** 500–1.000 adet "Sol metin / Sağ metin → JSON fark özeti (kategori, başlık, 1–2 cümle sade Türkçe açıklama)" örneğiyle `Bilge-1B-base` üzerinde LoRA ince ayarı yapıp `Q4_K_M` GGUF (~650 MB) olarak paketlemek; böylece Türkçe hukuk/teknik sözleşme farklarında sıfır format hatasıyla çalışan DiffAnyDoc'a özel yerel AI modeli sunmak.
- [x] DONE **TASK-33 — Anlamsal Paragraf Eşleştirme (Semantic Matching · `v0.9.0`):** Mevcut `onnxruntime` altyapısı üzerinden `intfloat/multilingual-e5-small` (ONNX, ~129 MB, MIT, 100 dil / Türkçe+İngilizce) ile farklı kelimelerle yeniden yazılmış ama anlamca aynı olan maddeleri/paragrafları silme+ekleme yerine eşleştirip göstermek; modüler arayüz sayesinde ileride `Bilge-embedding-1B` ONNX/GGUF sürümü çıktığında doğrudan desteklemek.
