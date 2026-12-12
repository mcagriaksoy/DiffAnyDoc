(() => {
  const I18N = {
    en: {
      page_title: "DiffAnyDoc: Document Intelligence, OCR, Shift Arrows & AI Diff",
      nav_how: "How it works",
      nav_features: "Features",
      nav_formats: "Formats",
      nav_install: "Install",
      nav_download: "Download",
      nav_contact: "Contact",
      hero_title: "Read, align, and understand every change across your documents.",
      hero_sub:
        "Automatic OCR for scanned PDFs, visual arrows for moved content, X-Ray page overlays, and offline AI summaries, all running locally on your machine.",
      cta_download: "Download Release",
      cta_github: "GitHub Repository",
      copy: "Copy",
      copied: "Copied",
      tab_text: "Text & Inline Diff",
      tab_pages: "Pages (PDF)",
      tab_tables: "Tables & CSV",
      tab_xray: "X-Ray Vision",
      tab_report: "PDF Report",
      cap_text: "Word-level inline diff, per-line merge arrows (→ / ←), and minimap.",
      cap_pages: "Side-by-side rendered PDF pages with bounding boxes around changes.",
      cap_tables: "Cell-aware spreadsheet and CSV comparison with merged-cell expansion.",
      cap_xray: "Pixel-registered overlay highlighting removed ink (red) and added ink (green).",
      cap_report: "Self-contained offline HTML / printable PDF report with SHA-256 checksums.",
      how_title: "How it works & who it's for",
      how_lead:
        "Drop any two files, even different formats or scanned PDFs. Everything runs inside a single local pipeline on your CPU.",
      svg_boundary: "100% LOCAL PIPELINE · DOCUMENTS NEVER LEAVE YOUR MACHINE",
      svg_s1_k: "1. ANY TWO FILES",
      svg_s1_t: "Cross-Format Input",
      svg_s1_n: "SHA-256 fast-check (0 ms)",
      svg_s2_k: "2. PARSE & OCR",
      svg_s2_t: "Unified Document IR",
      svg_s2_a: "Native parsers (no conversion)",
      svg_s2_b: "Auto RapidOCR for scans",
      svg_s2_n: "Document → Page → Block",
      svg_s3_k: "3. INSPECT & AI",
      svg_s3_t: "4-Layer Comparison",
      svg_s3_a: "• Word & table cell diff",
      svg_s3_b: "• Shift arrows (#1, #2) + X-Ray",
      svg_s3_c: "• Local AI (llamafile GGUF)",
      svg_s3_n: "Summarizes & explains edits",
      svg_s4_k: "4. OUTPUT",
      svg_s4_t: "Review & Export",
      svg_s4_a: "Side-by-side merge (→/←)",
      svg_s4_b: "Page marks & annotations",
      svg_s4_n: "HTML / PDF Audit Report",
      ai_title: "Local AI Document Inspection (100% Offline CPU)",
      ai_desc:
        "Instead of sending sensitive contracts or spreadsheets to a cloud LLM, DiffAnyDoc runs compact Apache-2.0 GGUF models locally via llamafile. The model inspects aligned diff blocks to separate harmless layout shifts from real wording or numeric changes, generates a summary of the document, and explains individual rows inline (✨ AI).",
      ai_def: "Default · ~215 MB",
      ai_built: "Built-in presets",
      ai_cust: "Bring your own",
      aud1_t: "Legal & Compliance",
      aud1_p: "Compare .docx drafts against signed or scanned .pdf contracts without uploading confidential files.",
      aud2_t: "Finance & Operations",
      aud2_p: "Catch changed numbers, dates, and merged cells across .xlsx workbooks and .csv exports.",
      aud3_t: "Engineering & QA",
      aud3_p: "Inspect scanned forms and drawings with X-Ray pixel overlays and Mark-on-page annotations.",
      aud4_t: "Developers & Writers",
      aud4_p: "Diff source code, Markdown, directory trees, and rich office documents in a single desktop tool.",
      feat_title: "Beyond plain text diffing",
      feat_lead:
        "Every format is parsed into a unified Document -> Page -> Block model, combining OCR, visual registration, shift-matching arrows, and local AI summaries.",
      f1_title: "Cross-Format Semantic & Table Diff",
      f1_badge: "PDF · DOCX · XLSX",
      f1_desc:
        "Compare a PDF against a Word document, or an Excel sheet against a CSV. Word-level inline highlights, table cell matching, and side-to-side line merging (→ / ←).",
      f1_meta: "Side-to-side merge (→ / ←) + live similarity score",
      f2_title: "Shift Arrows & X-Ray Vision",
      f2_badge: "#1, #2 · ⇄ Arrows",
      f2_desc:
        "Moved or reordered blocks across pages are paired sequentially (#1, #2…) with connecting arrows instead of false delete/insert pairs. X-Ray mode aligns scans (±4 pt) and marks red/green ink.",
      f2_meta: "Connecting shift arrows + 3-way overlay mode switch",
      f3_title: "Image PDF OCR & Offline AI Summary",
      f3_badge: "RapidOCR · llamafile AI",
      f3_desc:
        "Image-only PDFs and scans are OCR'd automatically via embedded RapidOCR (ONNX). Local CPU AI summarizes document changes, separates layout shifts from real edits, and explains rows inline.",
      f3_meta: "SHA-256 cached OCR + offline GGUF change summaries",
      f4_title: "3-Way Diff, Redline DOCX & Reports",
      f4_badge: "SHA-256 · DOCX · PDF",
      f4_desc:
        "Byte-identical files short-circuit in 0 ms via SHA-256. Compare folders with risk CSV summaries, run 3-way merges, inspect metadata/hidden chars, and export Track Changes (.docx) or PDF reports.",
      f4_meta: "Multi-tab sessions + Track Changes redline export",
      fmt_title: "Supported formats",
      fmt_lead: "Native parsers with zero external office suite dependencies.",
      th_format: "Format",
      th_ext: "Extensions",
      th_text: "Text & Inline",
      th_table: "Table Cells",
      th_visual: "Page / Pixel",
      th_ocr: "Auto OCR",
      yes: "Yes",
      na: "—",
      row_pdf: "PDF Documents",
      row_docx: "Word (Modern)",
      row_legacy: "Legacy Office & Rich Text",
      row_sheet: "Spreadsheets & Delimited",
      row_img: "Images & Scans",
      row_code: "Plain Text & Source Code",
      inst_title: "Install & Privacy",
      inst_lead: "Run as a native desktop app, local web server, or CLI tool.",
      inst_desktop_t: "Desktop & Source Install",
      inst_desktop_p:
        "Standalone Windows installers (.exe / .zip) and Linux AppImage bundles are available on GitHub Releases. Or run from source on Python 3.10–3.12:",
      priv_t: "Privacy & Architecture",
      priv_p: "Designed for legal, financial, and engineering workflows where documents cannot leave your machine.",
      priv_1: "No cloud APIs, no analytics, no background network requests.",
      priv_2: "Speculative preloading parses File A in the background while you pick File B.",
      priv_3: "GNOME / Cinnamon native shell via pywebview (WebKit2GTK / Edge WebView2).",
      priv_4: "File manager right-click integration for Nautilus, Nemo, Dolphin, and Windows.",
      contact_title: "Contact & Commercial Licensing",
      contact_lead: "Questions about team deployment, volume licensing, or technical support? Send a message directly.",
      lbl_name: "Name",
      lbl_email: "Email",
      lbl_topic: "Topic",
      opt_license: "Commercial / Team License",
      opt_support: "Technical Support",
      opt_feature: "Feature Request",
      opt_other: "Other",
      lbl_msg: "Message",
      btn_send: "Send Message",
      direct_t: "Direct Channels",
      direct_p: "Prefer email or public issue tracking? Use the channels below.",
      direct_mail: "Email:",
      direct_bugs: "Bug reports:",
      direct_ent: "On-premise / air-gapped team licensing inquiries are answered directly.",
      foot_desc: "Local-first desktop & CLI document intelligence for PDF, Word, Excel, scans, and code, with built-in OCR, X-Ray overlays, and offline AI summaries.",
      foot_product: "Product",
      foot_guides: "Guides",
      foot_legal: "Legal & Support",
      foot_privacy: "Privacy Policy",
      foot_terms: "Terms of Service",
      foot_eula: "EULA",
      foot_changelog: "Changelog",
      faq_title: "Frequently asked questions",
      faq_lead: "Quick answers about privacy, OCR, local AI, and licensing.",
      faq1_q: "Do my documents ever leave my computer?",
      faq1_a: "No. All parsing, RapidOCR recognition, X-Ray pixel diffing, and local GGUF AI summaries run 100% offline on your own machine with zero telemetry.",
      faq2_q: "Do I need to install Tesseract or Microsoft Office?",
      faq2_a: "No. DiffAnyDoc bundles RapidOCR (ONNX) for scanned PDFs and images, and parses DOCX, XLSX, DOC, ODT, and RTF natively without external office suites.",
      faq3_q: "Can I export Track Changes (.docx) or audit reports?",
      faq3_a: "Yes. You can export an offline HTML or printable PDF report with SHA-256 checksums, or a Track Changes (.docx) redline file that opens natively in Word and LibreOffice.",
      faq4_q: "How does the local AI work without internet?",
      faq4_a: "DiffAnyDoc downloads an Apache-2.0 GGUF model (such as Qwen2.5-0.5B or Qwen3-1.7B) once to your disk and runs it locally on your CPU via llamafile. You can also point it to an existing Ollama or local OpenAI-compatible server.",
      cl_title: "Changelog",
      cl_sub: "Recent releases and improvements",
      cl_73_1: "Minimalist Delta (Δ) app icon and animated Delta loading spinners across uploads, page rendering, and AI inspection.",
      cl_73_2: "New Apache-2.0 local AI presets: SmolLM2-1.7B-Instruct, Qwen3-1.7B, and Qwen3-4B.",
      cl_73_3: "Track Changes (.docx) redline export with native Word revisions (<w:del> / <w:ins>).",
      cl_73_4: "3-Way comparison (Base + Left A + Right B) and detailed folder risk summary CSV export.",
      cl_73_5: "Document metadata diff and hidden/zero-width Unicode character detection.",
      cl_73_6: "Clean 400/422 JSON error handling for corrupt or unreadable files instead of 500 errors.",
      cl_72_1: "3-way page overlay selector (Off / Show boxes / Show lines) in the headerbar.",
      cl_72_2: "Simplified plain-language Local AI summary view with 4-card metric overview.",
      cl_72_3: "Cross-document connecting shift arrows with unbroken sequential numbering (1..N).",
      err404_t: "Page not found",
      err404_p: "The page you requested does not exist or has moved.",
      err404_home: "Back to Home",
      dl_title: "Download DiffAnyDoc",
      dl_lead: "Standalone desktop builds and source installation. Everything runs locally with zero telemetry.",
      dl_available: "Available · v0.7.3",
      dl_win_desc: "Standalone installer (.exe) and portable archive (.zip) with embedded RapidOCR and Edge WebView2 shell.",
      dl_win_btn: "Download for Windows",
      dl_winget: "winget package: planned (coming soon)",
      dl_lin_desc: "AppImage and .tar.gz bundles for x86_64 desktops (GNOME, Cinnamon, KDE). Or install system GTK bindings for source runs:",
      dl_lin_btn: "Download AppImage / tar.gz",
      dl_soon: "Planned",
      dl_mac_desc: "Universal .dmg / .app bundle for Apple Silicon and Intel Macs is on the roadmap. Currently you can run the CLI and local web UI via Python 3.10–3.12:",
      dl_pypi_soon: "PyPI: Planned",
      dl_pip_desc: "PyPI package publishing is planned. Until then, install directly from the GitHub repository in a virtual environment (Python 3.10–3.12):",
      dl_verify_t: "Release Verification & Commercial Builds",
      dl_verify_p: "All official binaries are published on GitHub Releases with SHA-256 checksums. For team or commercial licensing inquiries, reach out via the contact form.",
      dl_all_rel: "All Releases & Checksums",
      priv_page_t: "Privacy Policy",
      terms_page_t: "Terms of Service",
      eula_page_t: "End User License Agreement (EULA)",
      guide_pdf_t: "Comparing a PDF against a Word document without converting it",
      guide_xray_t: "Checking scanned PDFs with X-Ray overlay",
      guide_ocr_t: "Comparing scanned contracts offline with built-in OCR",
      cta_get_app: "Get DiffAnyDoc",
      form_sent: "Message sent. Thank you!",
      form_mailto: "Opening your email client...",
      form_err: "Could not send message. Please email contact@diffanydoc.com.",
      close: "Close",
      footer_note: "Local-first document comparison · diffanydoc.com",
    },
    tr: {
      page_title: "DiffAnyDoc: OCR, Kayma Okları ve Yerel AI Belge Analizi",
      nav_how: "Nasıl Çalışır",
      nav_features: "Özellikler",
      nav_formats: "Formatlar",
      nav_install: "Kurulum",
      nav_download: "İndir",
      nav_contact: "İletişim",
      hero_title: "Belgelerinizdeki her değişikliği okuyun, eşleştirin ve özetleyin.",
      hero_sub:
        "Taranmış PDF'ler için otomatik OCR, taşınan bölümler için görsel oklar, X-Ray sayfa bindirmesi ve çevrimdışı AI özeti, tamamen kendi bilgisayarınızda.",
      cta_download: "Sürümü İndir",
      cta_github: "GitHub Deposu",
      copy: "Kopyala",
      copied: "Kopyalandı",
      tab_text: "Metin & Satır İçi",
      tab_pages: "Sayfalar (PDF)",
      tab_tables: "Tablolar & CSV",
      tab_xray: "X-Ray Görünümü",
      tab_report: "PDF Raporu",
      cap_text: "Kelime bazlı satır içi vurgulama, satır birleştirme okları (→ / ←) ve mini harita.",
      cap_pages: "Değişen bölgeleri kutularla işaretleyen yan yana PDF sayfa görünümü.",
      cap_tables: "Birleştirilmiş hücre genişletmeli, hücre farkındalıklı Excel ve CSV karşılaştırması.",
      cap_xray: "Silinen mürekkebi kırmızı, eklenen mürekkebi yeşil gösteren piksel hizalı bindirme.",
      cap_report: "SHA-256 doğrulama özetli, çevrimdışı HTML ve yazdırılabilir PDF raporu.",
      how_title: "Nasıl çalışır ve kimler için?",
      how_lead:
        "Farklı formatlarda veya taranmış PDF olsalar bile iki dosyayı bırakın. Tüm süreç tek bir yerel hat üzerinden CPU'nuzda çalışır.",
      svg_boundary: "%100 YEREL HAT · BELGELERİNİZ MAKİNENİZDEN ASLA ÇIKMAZ",
      svg_s1_k: "1. İKİ DOSYA",
      svg_s1_t: "Çapraz Format Girişi",
      svg_s1_n: "SHA-256 hızlı kontrol (0 ms)",
      svg_s2_k: "2. AYRIŞTIR & OCR",
      svg_s2_t: "Ortak Belge Modeli",
      svg_s2_a: "Yerleşik okuyucular (çeviri yok)",
      svg_s2_b: "Taramalar için oto RapidOCR",
      svg_s2_n: "Document → Page → Block",
      svg_s3_k: "3. İNCELE & AI",
      svg_s3_t: "4 Katmanlı Analiz",
      svg_s3_a: "• Kelime & tablo hücresi farkı",
      svg_s3_b: "• Kayma okları (#1, #2) + X-Ray",
      svg_s3_c: "• Yerel AI (llamafile GGUF)",
      svg_s3_n: "Değişiklikleri özetler & açıklar",
      svg_s4_k: "4. ÇIKTI",
      svg_s4_t: "Birleştir & Raporla",
      svg_s4_a: "Karşılıklı birleştirme (→/←)",
      svg_s4_b: "Sayfa işaretleri & notlar",
      svg_s4_n: "HTML / PDF Denetim Raporu",
      ai_title: "Yerel Yapay Zeka Belge İncelemesi (%100 Çevrimdışı CPU)",
      ai_desc:
        "Hassas sözleşmeleri veya tabloları bulut LLM'lere göndermek yerine DiffAnyDoc, llamafile üzerinden kompakt Apache-2.0 GGUF modellerini yerel olarak çalıştırır. Model hizalanmış fark bloklarını inceleyerek masum düzen kaymalarını gerçek metin/sayı değişikliklerinden ayırır, belge özeti çıkarır ve satırları tek tek açıklar (✨ AI).",
      ai_def: "Varsayılan · ~215 MB",
      ai_built: "Hazır profiller",
      ai_cust: "Kendi modelini seç",
      aud1_t: "Hukuk & Uyumluluk",
      aud1_p: "Gizli dosyaları buluta yüklemeden .docx taslaklarını imzalı veya taranmış .pdf sözleşmelerle karşılaştırın.",
      aud2_t: "Finans & Operasyon",
      aud2_p: ".xlsx çalışma kitapları ve .csv çıktılarındaki değişen rakamları, tarihleri ve birleşik hücreleri yakalayın.",
      aud3_t: "Mühendislik & Kalite",
      aud3_p: "Taranmış formları ve çizimleri X-Ray piksel bindirmesi ve sayfa içi kutu işaretlemeyle inceleyin.",
      aud4_t: "Geliştiriciler & Yazarlar",
      aud4_p: "Kaynak kodu, Markdown, klasör ağaçları ve ofis belgelerini tek masaüstü aracında karşılaştırın.",
      feat_title: "Düz metin karşılaştırmanın ötesinde",
      feat_lead:
        "Her format ortak Document -> Page -> Block modeline dönüştürülür: OCR, görsel hizalama, kayma okları ve yerel AI özetleri tek yerde.",
      f1_title: "Çapraz Format Anlamsal & Tablo Farkı",
      f1_badge: "PDF · DOCX · XLSX",
      f1_desc:
        "Bir PDF dosyasını Word belgesiyle veya Excel tablosunu CSV ile karşılaştırın. Kelime bazlı vurgulama, tablo hücresi eşleştirme ve karşılıklı satır birleştirme (→ / ←) sunar.",
      f1_meta: "Karşılıklı satır birleştirme (→ / ←) + anlık benzerlik skoru",
      f2_title: "Kayma Okları & X-Ray Görünümü",
      f2_badge: "#1, #2 · ⇄ Oklar",
      f2_desc:
        "Sayfalar arası yeri değişen bloklar sahte silme/ekleme yerine numaralı oklarla (#1, #2…) bağlanır. X-Ray modu tarayıcı kaymalarını (±4 pt) telafi edip kırmızı/yeşil mürekkebi gösterir.",
      f2_meta: "Bağlantılı kayma okları + 3 konumlu overlay anahtarı",
      f3_title: "Resim PDF OCR & Çevrimdışı AI Özeti",
      f3_badge: "RapidOCR · llamafile AI",
      f3_desc:
        "Resim/taranmış PDF'ler gömülü RapidOCR (ONNX) ile otomatik okunur. Yerel CPU AI değişiklikleri özetler, düzen kaymalarını gerçek düzenlemelerden ayırır ve satırları açıklar.",
      f3_meta: "SHA-256 önbellekli OCR + çevrimdışı GGUF değişiklik özeti",
      f4_title: "3-Yönlü Fark, Redline DOCX & Raporlar",
      f4_badge: "SHA-256 · DOCX · PDF",
      f4_desc:
        "Bayt düzeyinde aynı dosyalar SHA-256 ile 0 ms'de atlanır. Klasör risk CSV özeti alın, 3-yönlü karşılaştırma yapın, metadata/gizli karakterleri denetleyin ve Track Changes (.docx) veya PDF raporu alın.",
      f4_meta: "Çoklu sekme oturumları + Track Changes .docx dışa aktarma",
      fmt_title: "Desteklenen formatlar",
      fmt_lead: "Harici ofis paketi gerektirmeyen yerleşik ayrıştırıcılar.",
      th_format: "Format",
      th_ext: "Uzantılar",
      th_text: "Metin & Satır İçi",
      th_table: "Tablo Hücresi",
      th_visual: "Sayfa / Piksel",
      th_ocr: "Otomatik OCR",
      yes: "Var",
      na: "—",
      row_pdf: "PDF Belgeleri",
      row_docx: "Word (Modern)",
      row_legacy: "Eski Ofis & Zengin Metin",
      row_sheet: "Tablolar & Ayrılmış Veri",
      row_img: "Görseller & Taramalar",
      row_code: "Düz Metin & Kaynak Kod",
      inst_title: "Kurulum & Gizlilik",
      inst_lead: "Yerel masaüstü uygulaması, yerel web sunucusu veya CLI olarak çalıştırın.",
      inst_desktop_t: "Masaüstü & Kaynaktan Kurulum",
      inst_desktop_p:
        "Windows (.exe / .zip) ve Linux (AppImage) paketleri GitHub Releases üzerinden indirilebilir. Kaynaktan kurmak için (Python 3.10–3.12):",
      priv_t: "Gizlilik & Mimari",
      priv_p: "Belgelerin cihaz dışına çıkamadığı hukuk, finans ve mühendislik süreçleri için tasarlandı.",
      priv_1: "Bulut API'si, analitik veya arka plan ağ isteği yoktur.",
      priv_2: "Spekülatif ön yükleme, siz B dosyasını seçerken A dosyasını arka planda hazırlar.",
      priv_3: "pywebview (WebKit2GTK / Edge WebView2) ile GNOME ve Cinnamon uyumlu arayüz.",
      priv_4: "Nautilus, Nemo, Dolphin ve Windows için sağ tık dosya menüsü entegrasyonu.",
      contact_title: "İletişim & Ticari Lisanslama",
      contact_lead: "Ekip kurulumu, toplu lisanslama veya teknik destek için doğrudan mesaj gönderin.",
      lbl_name: "Ad Soyad",
      lbl_email: "E-posta",
      lbl_topic: "Konu",
      opt_license: "Ticari / Ekip Lisansı",
      opt_support: "Teknik Destek",
      opt_feature: "Özellik İsteği",
      opt_other: "Diğer",
      lbl_msg: "Mesaj",
      btn_send: "Mesaj Gönder",
      direct_t: "Doğrudan Kanallar",
      direct_p: "E-posta veya GitHub üzerinden ulaşmayı tercih ederseniz:",
      direct_mail: "E-posta:",
      direct_bugs: "Hata bildirimi:",
      direct_ent: "Kurum içi / internetsiz (air-gapped) ekip lisans talepleri doğrudan yanıtlanır.",
      foot_desc: "PDF, Word, Excel, tarama ve kod dosyaları için yerel öncelikli masaüstü ve CLI belge analizi, dahili OCR, X-Ray bindirmesi ve çevrimdışı AI özetleriyle.",
      foot_product: "Ürün",
      foot_guides: "Rehberler",
      foot_legal: "Yasal & Destek",
      foot_privacy: "Gizlilik Politikası",
      foot_terms: "Kullanım Koşulları",
      foot_eula: "EULA",
      foot_changelog: "Sürüm Notları",
      faq_title: "Sıkça sorulan sorular",
      faq_lead: "Gizlilik, OCR, yerel yapay zeka ve lisanslama hakkında kısa yanıtlar.",
      faq1_q: "Belgelerim bilgisayarımdan dışarı çıkıyor mu?",
      faq1_a: "Hayır. Tüm ayrıştırma, RapidOCR tanıma, X-Ray piksel farkı ve yerel GGUF AI özetleri sıfır telemetri ile %100 çevrimdışı olarak kendi bilgisayarınızda çalışır.",
      faq2_q: "Tesseract veya Microsoft Office kurmam gerekiyor mu?",
      faq2_a: "Hayır. DiffAnyDoc taranmış PDF ve görseller için RapidOCR (ONNX) içerir; DOCX, XLSX, DOC, ODT ve RTF dosyalarını harici ofis programı olmadan okur.",
      faq3_q: "Word Track Changes (.docx) veya denetim raporu alabilir miyim?",
      faq3_a: "Evet. SHA-256 doğrulama özetli çevrimdışı HTML/PDF raporu veya Word ve LibreOffice'te doğrudan Değişiklikleri İzle olarak açılan redline .docx çıktısı alabilirsiniz.",
      faq4_q: "Yerel yapay zeka internetsiz nasıl çalışıyor?",
      faq4_a: "DiffAnyDoc, Apache-2.0 lisanslı bir GGUF modelini (ör. Qwen2.5-0.5B veya Qwen3-1.7B) diskinize bir kez indirir ve llamafile ile CPU üzerinde çalıştırır. İsterseniz mevcut Ollama veya yerel OpenAI-uyumlu sunucunuza da bağlayabilirsiniz.",
      cl_title: "Sürüm Notları",
      cl_sub: "Son sürümler ve iyileştirmeler",
      cl_73_1: "Minimalist Delta (Δ) uygulama ikonu ve yükleme/sayfa/AI aşamaları için dönen Delta yüklenme göstergesi.",
      cl_73_2: "Yeni Apache-2.0 yerel AI profilleri: SmolLM2-1.7B-Instruct, Qwen3-1.7B ve Qwen3-4B.",
      cl_73_3: "Word'de doğrudan açılan Track Changes (.docx) redline dışa aktarma (<w:del> / <w:ins>).",
      cl_73_4: "3-Yönlü karşılaştırma (Base + Sol A + Sağ B) ve detaylı klasör risk özeti CSV çıktısı.",
      cl_73_5: "Belge metadata farkı ve görünmez/sıfır genişlikli Unicode karakter tespiti.",
      cl_73_6: "Bozuk veya okunamayan dosyalarda 500 yerine temiz 400/422 JSON hata yanıtları.",
      cl_72_1: "Üst çubukta 3 konumlu sayfa kaplama seçici (Off / Show boxes / Show lines).",
      cl_72_2: "4 kartlı metrik özetli sadeleştirilmiş Yerel AI özet görünümü.",
      cl_72_3: "Kesintisiz numaralı (1..N) belgeler arası kayma okları.",
      err404_t: "Sayfa bulunamadı",
      err404_p: "Aradığınız sayfa mevcut değil veya taşınmış.",
      err404_home: "Ana Sayfaya Dön",
      dl_title: "DiffAnyDoc İndir",
      dl_lead: "Bağımsız masaüstü paketleri ve kaynaktan kurulum. Her şey sıfır telemetri ile yerel olarak çalışır.",
      dl_available: "Yayında · v0.7.3",
      dl_win_desc: "Gömülü RapidOCR ve Edge WebView2 arayüzüyle tek dosya kurulum (.exe) ve taşınabilir arşiv (.zip).",
      dl_win_btn: "Windows için İndir",
      dl_winget: "winget paketi: planlandı (yakında)",
      dl_lin_desc: "x86_64 masaüstleri (GNOME, Cinnamon, KDE) için AppImage ve .tar.gz paketleri. Kaynaktan çalıştırmak için sistem GTK paketleri:",
      dl_lin_btn: "AppImage / tar.gz İndir",
      dl_soon: "Planlandı",
      dl_mac_desc: "Apple Silicon ve Intel Mac'ler için evrensel .dmg / .app paketi yol haritasında. Şu an Python 3.10–3.12 ile CLI ve yerel web arayüzünü çalıştırabilirsiniz:",
      dl_pypi_soon: "PyPI: Planlandı",
      dl_pip_desc: "PyPI paketi yakında eklenecek. O zamana kadar GitHub deposundan sanal ortamda (Python 3.10–3.12) kurabilirsiniz:",
      dl_verify_t: "Sürüm Doğrulama & Ticari Paketler",
      dl_verify_p: "Tüm resmi derlemeler GitHub Releases üzerinde SHA-256 doğrulama özetleriyle yayınlanır. Ekip veya ticari lisans talepleri için iletişim formunu kullanabilirsiniz.",
      dl_all_rel: "Tüm Sürümler & Checksumlar",
      priv_page_t: "Gizlilik Politikası",
      terms_page_t: "Kullanım Koşulları",
      eula_page_t: "Son Kullanıcı Lisans Sözleşmesi (EULA)",
      guide_pdf_t: "PDF ve Word belgesini format dönüştürmeden karşılaştırma",
      guide_xray_t: "Taranmış PDF'leri X-Ray bindirmesiyle inceleme",
      guide_ocr_t: "Dahili OCR ile taranmış sözleşmeleri çevrimdışı karşılaştırma",
      cta_get_app: "DiffAnyDoc'u İndir",
      form_sent: "Mesajınız iletildi. Teşekkürler!",
      form_mailto: "E-posta istemciniz açılıyor...",
      form_err: "Gönderilemedi. Lütfen contact@diffanydoc.com adresine yazın.",
      close: "Kapat",
      footer_note: "Yerel öncelikli belge karşılaştırma · diffanydoc.com",
    },
  };

  const VIEWS = {
    text: { src: "assets/textview.png", capKey: "cap_text" },
    pages: { src: "assets/pageview.png", capKey: "cap_pages" },
    tables: { src: "assets/pageview-table.png", capKey: "cap_tables" },
    xray: { src: "assets/xray.png", capKey: "cap_xray" },
    report: { src: "assets/report.png", capKey: "cap_report" },
  };

  function getPref(key) {
    try {
      return typeof localStorage !== "undefined" ? localStorage.getItem(key) : null;
    } catch {
      return null;
    }
  }

  function setPref(key, val) {
    try {
      if (typeof localStorage !== "undefined") localStorage.setItem(key, val);
    } catch {
      /* ignore storage restrictions */
    }
  }

  let lang = getPref("dad_lang") || "en";
  if (!I18N[lang]) lang = "en";
  let currentView = "text";

  function applyI18n() {
    const dict = I18N[lang];
    document.documentElement.lang = lang;
    if (document.getElementById("showcase-img")) {
      document.title = dict.page_title;
    }
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (dict[key] !== undefined) el.textContent = dict[key];
    });
    const langBtn = document.getElementById("lang-toggle");
    if (langBtn) langBtn.textContent = lang === "en" ? "TR" : "EN";
    updateCaption();
  }

  function updateCaption() {
    const cap = document.getElementById("showcase-caption");
    const view = VIEWS[currentView];
    if (cap && view) cap.textContent = I18N[lang][view.capKey];
  }

  // Theme handling
  function applyTheme(theme) {
    if (theme === "dark" || theme === "light") {
      document.documentElement.setAttribute("data-theme", theme);
      setPref("dad_theme", theme);
    }
    const btn = document.getElementById("theme-toggle");
    const isDark =
      document.documentElement.getAttribute("data-theme") === "dark" ||
      (!document.documentElement.hasAttribute("data-theme") &&
        window.matchMedia("(prefers-color-scheme: dark)").matches);
    if (btn) btn.textContent = isDark ? "☀" : "☾";
  }

  const savedTheme = getPref("dad_theme");
  if (savedTheme) applyTheme(savedTheme);
  else applyTheme(null);

  document.getElementById("theme-toggle")?.addEventListener("click", () => {
    const currentlyDark =
      document.documentElement.getAttribute("data-theme") === "dark" ||
      (!document.documentElement.hasAttribute("data-theme") &&
        window.matchMedia("(prefers-color-scheme: dark)").matches);
    applyTheme(currentlyDark ? "light" : "dark");
  });

  document.getElementById("lang-toggle")?.addEventListener("click", () => {
    lang = lang === "en" ? "tr" : "en";
    setPref("dad_lang", lang);
    applyI18n();
  });

  // Showcase tabs
  const imgEl = document.getElementById("showcase-img");
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const viewKey = btn.getAttribute("data-view");
      if (!VIEWS[viewKey] || !imgEl) return;
      currentView = viewKey;
      document.querySelectorAll(".tab-btn").forEach((b) => {
        b.classList.toggle("active", b === btn);
        b.setAttribute("aria-selected", b === btn ? "true" : "false");
      });
      imgEl.src = VIEWS[viewKey].src;
      updateCaption();
    });
  });

  // Copy command button
  const copyBtn = document.getElementById("copy-cmd");
  copyBtn?.addEventListener("click", async () => {
    const text = document.getElementById("hero-cmd")?.textContent || "";
    try {
      await navigator.clipboard.writeText(text);
      copyBtn.textContent = I18N[lang].copied;
      setTimeout(() => {
        copyBtn.textContent = I18N[lang].copy;
      }, 1400);
    } catch {
      /* ignore clipboard error on insecure origin */
    }
  });

  // Lightbox dialog for screenshots
  const dialog = document.getElementById("img-dialog");
  const dialogImg = document.getElementById("dialog-img");
  document.querySelectorAll(".zoomable, #showcase-img").forEach((img) => {
    img.addEventListener("click", () => {
      if (!dialog || !dialogImg) return;
      dialogImg.src = img.src;
      dialogImg.alt = img.alt;
      dialog.showModal();
    });
  });
  document.getElementById("dialog-close")?.addEventListener("click", () => dialog?.close());
  dialog?.addEventListener("click", (e) => {
    if (e.target === dialog) dialog.close();
  });

  // Contact form (uses data-endpoint if configured, otherwise mailto fallback)
  const contactForm = document.getElementById("contact-form");
  const formStatus = document.getElementById("form-status");
  contactForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const endpoint = contactForm.getAttribute("data-endpoint")?.trim();
    const data = new FormData(contactForm);
    if (!endpoint) {
      const subject = encodeURIComponent(`[DiffAnyDoc] ${data.get("topic")}`);
      const body = encodeURIComponent(
        `Name: ${data.get("name")}\nEmail: ${data.get("email")}\n\n${data.get("message")}`
      );
      if (formStatus) formStatus.textContent = I18N[lang].form_mailto;
      window.location.href = `mailto:contact@diffanydoc.com?subject=${subject}&body=${body}`;
      return;
    }
    try {
      const res = await fetch(endpoint, {
        method: "POST",
        headers: { Accept: "application/json" },
        body: data,
      });
      if (!res.ok) throw new Error("request failed");
      contactForm.reset();
      if (formStatus) formStatus.textContent = I18N[lang].form_sent;
    } catch {
      if (formStatus) formStatus.textContent = I18N[lang].form_err;
    }
  });

  applyI18n();
})();
