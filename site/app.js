(() => {
  const I18N = {
    en: {
      page_title: "DiffAnyDoc: Compare Any Document Side by Side, Offline",
      nav_home: "Home",
      nav_how: "How it works",
      nav_features: "Features",
      nav_formats: "Formats",
      nav_install: "Install",
      nav_download: "Download",
      nav_guides: "Guides",
      nav_contact: "Contact",
      hero_title: "Compare anything, even in different formats, orders, or wording.",
      hero_sub:
        "Match a Word draft against a scanned PDF, trace paragraphs that moved to another page, or inspect tables and images side by side, 100% offline.",
      cta_download: "Download",
      cta_how: "See How It Works",
      hero_trust: "Windows / Linux / CLI · 100% Offline · No telemetry or account required",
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
        "Open any two files, even in different formats or as scanned PDFs. Everything stays private on your computer.",
      step1_t: "Pick any two files",
      step1_p: "Drop a PDF, Word file, spreadsheet, or scanned image on each side. You can even compare a Word draft directly against a PDF.",
      step2_t: "See every change clearly",
      step2_p: "Scanned pages are read automatically. Changed words are highlighted, moved paragraphs are linked with arrows, and local AI summarizes what matters.",
      step3_t: "Merge or export a report",
      step3_p: "Accept changes line by line, mark spots directly on pages, or save a clean PDF report or Word Track Changes file.",
      ex_title: "Example: Comparing two PDF invoices",
      ex_lead: "Suppose you have two PDF invoices (even if one is a scan or items moved to another page). DiffAnyDoc inspects them in three separate ways:",
      ex1_t: "1. As normal text",
      ex1_p: "Highlights exact changed amounts, dates, and wording line by line.",
      ex2_t: "2. As OCR & scan overlay",
      ex2_p: "Reads image-only scanned PDFs automatically and shows pixel-level red/green differences.",
      ex3_t: "3. As position changes",
      ex3_p: "Links moved lines or sections across pages with numbered arrows (#1, #2) instead of false deletions.",
      ai_title: "Private AI Summary (100% Offline)",
      ai_desc:
        "Your contracts and spreadsheets are never sent to the cloud. DiffAnyDoc includes optional offline AI models that run directly on your computer to summarize what changed, separate layout shifts from real edits, and explain differences in plain language.",
      ai_def: "Qwen2.5-0.5B",
      ai_built: "Qwen3 / SmolLM2",
      ai_bilge: "Preparing",
      ai_cust: "GGUF / Ollama",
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
      new_badge: "New",
      new_ai_t: "Offline AI Summary",
      new_ai_p1:
        "Reviewing technical datasheets, supplier invoices, or long contracts? Local AI models inspect every changed line on your CPU and summarize what actually matters.",
      new_ai_p2:
        "It separates harmless layout shifts from real wording or numeric edits, and explains individual rows inline without sending a single byte online.",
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
      inst_title: "Ready to compare?",
      inst_lead: "Install in seconds on Windows or Linux. No account or internet connection required.",
      inst_desktop_t: "Get the Desktop App",
      inst_desktop_p:
        "Download the standalone Windows installer (.exe) or Linux AppImage directly. Source and CLI instructions are also available on the download page.",
      priv_t: "Built for Privacy",
      priv_p: "Designed for legal, financial, and engineering teams whose documents must stay on-device.",
      priv_1: "100% offline: no cloud uploads, no analytics, no tracking.",
      priv_2: "Works on scanned PDFs automatically with built-in OCR.",
      priv_3: "Clean native interface for Windows and Linux desktops.",
      priv_4: "Right-click any two files in your file manager to compare.",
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
      guides_title: "Guides & Common Questions",
      guides_lead: "Real document comparison problems and how DiffAnyDoc handles them without cloud uploads or lossy conversion.",
      g1_t: "Why do plain diff tools break when a paragraph moves?",
      g1_p: "Standard line-by-line tools mark moved clauses as deleted and re-added. See how numbered arrows (#1, #2) track moved content cleanly.",
      g2_t: "How can I compare a PDF against a Word (.docx) file?",
      g2_p: "Converting PDF back to Word creates noisy formatting artifacts. Compare both formats directly through a shared document model.",
      g3_t: "Why do scanned PDFs fail regular pixel comparisons?",
      g3_p: "A 2 mm scanner offset lights up the whole page in naive image diffs. X-Ray registration compensates for shift before highlighting ink changes.",
      g4_t: "How do I compare scanned contracts without cloud OCR?",
      g4_p: "Built-in RapidOCR reads image-only PDFs and photos automatically on your machine, with SHA-256 caching and zero Tesseract setup.",
      g5_t: "How can I get AI summaries without uploading confidential files?",
      g5_p: "Run compact open-weights models locally on your CPU, then export Word Track Changes (.docx) or SHA-256 audit reports.",
      read_guide: "Read guide",
      consent_text: "We store theme/language preferences locally and only load privacy-friendly Cloudflare Web Analytics if you accept.",
      consent_essential: "Essential Only",
      consent_accept: "Accept",
      consent_privacy: "Privacy Policy",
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
      page_title: "DiffAnyDoc: Belgeleri Yan Yana, Çevrimdışı Karşılaştırın",
      nav_home: "Ana Sayfa",
      nav_how: "Nasıl Çalışır",
      nav_features: "Özellikler",
      nav_formats: "Formatlar",
      nav_install: "Kurulum",
      nav_download: "İndir",
      nav_guides: "Rehberler",
      nav_contact: "İletişim",
      hero_title: "Farklı format, sıra veya ifadede olsa bile her şeyi karşılaştırın.",
      hero_sub:
        "Bir Word taslağını taranmış PDF ile eşleştirin, başka sayfaya kayan paragrafları oklarla izleyin veya tablolarla görselleri yan yana inceleyin, %100 çevrimdışı.",
      cta_download: "İndir",
      cta_how: "Nasıl Çalışır?",
      hero_trust: "Windows / Linux / CLI · %100 Çevrimdışı · Telemetri ve hesap gerektirmez",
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
        "Farklı formatlarda veya taranmış PDF olsalar bile iki dosyayı açın. Her şey bilgisayarınızda gizli kalır.",
      step1_t: "İki dosya seçin",
      step1_p: "Her iki tarafa PDF, Word, Excel tablosu veya taranmış görsel bırakın. Bir Word taslağını doğrudan PDF ile bile karşılaştırabilirsiniz.",
      step2_t: "Her değişikliği net görün",
      step2_p: "Taranmış sayfalar otomatik okunur. Değişen kelimeler vurgulanır, taşınan paragraflar oklarla bağlanır ve yerel AI önemli farkları özetler.",
      step3_t: "Birleştirin veya rapor alın",
      step3_p: "Değişiklikleri satır satır aktarın, sayfalar üzerine not işaretleyin veya temiz bir PDF raporu ya da Word Track Changes dosyası kaydedin.",
      ex_title: "Örnek: İki PDF faturasını karşılaştırma",
      ex_lead: "Elinizde iki PDF faturası olduğunu düşünün (biri tarama olsa veya kalemler başka sayfaya kaysa bile). DiffAnyDoc üç ayrı katmanda gösterir:",
      ex1_t: "1. Normal metin olarak",
      ex1_p: "Değişen tutarları, tarihleri ve satırları kelime bazında vurgular.",
      ex2_t: "2. OCR ve tarama bindirmesi olarak",
      ex2_p: "Resim olan taranmış PDF'leri otomatik okur ve piksel farklarını kırmızı/yeşil gösterir.",
      ex3_t: "3. Konum değişiklikleri olarak",
      ex3_p: "Yeri değişen satır ve bölümleri yanlışlıkla silindi göstermek yerine numaralı oklarla (#1, #2) bağlar.",
      ai_title: "Gizli Yerel AI Özeti (%100 Çevrimdışı)",
      ai_desc:
        "Sözleşmeleriniz ve tablolarınız asla buluta gönderilmez. DiffAnyDoc, doğrudan bilgisayarınızda çalışan isteğe bağlı çevrimdışı AI modelleriyle nelerin değiştiğini sade bir dille özetler.",
      ai_def: "Qwen2.5-0.5B",
      ai_built: "Qwen3 / SmolLM2",
      ai_bilge: "Hazırlanıyor",
      ai_cust: "GGUF / Ollama",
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
      new_badge: "Yeni",
      new_ai_t: "Çevrimdışı AI Özeti",
      new_ai_p1:
        "Teknik veri sayfalarını (datasheet), tedarikçi faturalarını veya uzun sözleşmeleri mi inceliyorsunuz? Yerel AI modelleri değişen her satırı CPU'nuzda inceleyip önemli farkları özetler.",
      new_ai_p2:
        "Masum düzen kaymalarını gerçek metin veya tutar değişikliklerinden ayırır, tek bir bayt bile internete göndermeden satırları açıklar.",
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
      inst_title: "Karşılaştırmaya hazır mısınız?",
      inst_lead: "Windows veya Linux'a saniyeler içinde kurun. Hesap veya internet bağlantısı gerekmez.",
      inst_desktop_t: "Masaüstü Uygulamasını Edinin",
      inst_desktop_p:
        "Windows kurulumunu (.exe) veya Linux AppImage paketini doğrudan indirin. Kaynak kod ve CLI kurulumu da indirme sayfasında yer alır.",
      priv_t: "Gizlilik Odaklı Tasarım",
      priv_p: "Belgelerinin cihaz dışına çıkmasını istemeyen hukuk, finans ve mühendislik ekipleri için tasarlandı.",
      priv_1: "%100 çevrimdışı: bulut yüklemesi, analitik veya takip yok.",
      priv_2: "Dahili OCR ile taranmış PDF'lerde otomatik çalışır.",
      priv_3: "Windows ve Linux masaüstleri için sade, hızlı arayüz.",
      priv_4: "Dosya yöneticinizde iki dosyaya sağ tıklayıp karşılaştırın.",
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
      guides_title: "Rehberler ve Sıkça Sorulan Sorunlar",
      guides_lead: "Gerçek belge karşılaştırma problemleri ve DiffAnyDoc'un buluta yüklemeden sunduğu çözümler.",
      g1_t: "Düz diff araçları taşınan paragraflarda neden bozulur?",
      g1_p: "Klasik satır bazlı araçlar yeri değişen maddeleri silindi ve yeniden eklendi gösterir. Numaralı okların (#1, #2) bunu nasıl çözdüğünü görün.",
      g2_t: "PDF ile Word (.docx) dosyasını dönüştürmeden nasıl karşılaştırırım?",
      g2_p: "PDF'i Word'e çevirmek biçim bozulmalarına yol açar. İki formatı ortak belge modeli üzerinden doğrudan karşılaştırın.",
      g3_t: "Taranmış PDF'lerde piksel karşılaştırması neden tüm sayfayı boyar?",
      g3_p: "2 mm tarayıcı kayması bile klasik piksel farkında tüm sayfayı değiştirir. X-Ray hizalaması önce kaymayı telafi eder.",
      g4_t: "Bulut OCR kullanmadan taranmış sözleşmeleri nasıl karşılaştırırım?",
      g4_p: "Dahili RapidOCR resim PDF'leri ve fotoğrafları bilgisayarınızda otomatik okur; Tesseract kurulumu gerekmez.",
      g5_t: "Gizli dosyaları yüklemeden nasıl AI özeti alırım?",
      g5_p: "Açık ağırlıklı kompakt modelleri CPU'nuzda yerel çalıştırın, ardından Word Track Changes (.docx) veya SHA-256 raporu alın.",
      read_guide: "Rehberi oku",
      consent_text: "Tema ve dil tercihinizi tarayıcınızda saklıyoruz; çerezsiz Cloudflare Web Analytics yalnızca onay verirseniz yüklenir.",
      consent_essential: "Sadece Zorunlu",
      consent_accept: "Kabul Et",
      consent_privacy: "Gizlilik Politikası",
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

  const ASSET_PREFIX = location.pathname.includes("/tr") ? "../" : "";
  const VIEWS = {
    text: { src: `${ASSET_PREFIX}assets/hero-ui.png`, capKey: "cap_text" },
    pages: { src: `${ASSET_PREFIX}assets/pageview.png`, capKey: "cap_pages" },
    tables: { src: `${ASSET_PREFIX}assets/pageview-table.png`, capKey: "cap_tables" },
    xray: { src: `${ASSET_PREFIX}assets/xray.png`, capKey: "cap_xray" },
    report: { src: `${ASSET_PREFIX}assets/report.png`, capKey: "cap_report" },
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

  let lang = location.pathname.includes("/tr") ? "tr" : (getPref("dad_lang") || "en");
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
    // Brand suffix cycle: Doc (blue) -> PDF (red) -> Image (green) -> Text (brown) -> Thing (black/text)
  const brandCycle = document.getElementById("brand-cycle");
  if (brandCycle && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const words = [
      { text: "Doc", cls: "" },
      { text: "PDF", cls: "is-pdf" },
      { text: "Image", cls: "is-image" },
      { text: "Text", cls: "is-text" },
      { text: "Thing", cls: "is-thing" },
    ];
    let idx = 0;
    setInterval(() => {
      brandCycle.classList.add("is-fade");
      setTimeout(() => {
        idx = (idx + 1) % words.length;
        brandCycle.textContent = words[idx].text;
        brandCycle.classList.remove("is-pdf", "is-image", "is-text", "is-thing", "is-fade");
        if (words[idx].cls) brandCycle.classList.add(words[idx].cls);
      }, 220);
    }, 2400);
  }

  // Randomize Hero background Delta triangles & dashed shift arrows on each load
  const heroBg = document.getElementById("hero-bg");
  if (heroBg) {
    const NS = "http://www.w3.org/2000/svg";
    const rnd = (min, max) => Math.round(min + Math.random() * (max - min));
    const el = (tag, attrs) => {
      const n = document.createElementNS(NS, tag);
      for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
      return n;
    };
    heroBg.textContent = "";

    // Left and right margin zones (avoid center text/showcase)
    const zones = [
      [35, 225],
      [1155, 1385],
    ];
    zones.forEach(([xMin, xMax]) => {
      // 2 Delta triangles per side
      for (let i = 0; i < 2; i++) {
        const cx = rnd(xMin + 25, xMax - 25);
        const cy = rnd(55 + i * 210, 180 + i * 210);
        const s = rnd(24, 46);
        const rot = rnd(-28, 28);
        const pts = `${cx},${cy - s} ${cx - s * 0.9},${cy + s * 0.7} ${cx + s * 0.9},${cy + s * 0.7}`;
        heroBg.appendChild(
          el("polygon", {
            points: pts,
            stroke: "var(--accent)",
            "stroke-width": "1.8",
            "stroke-linejoin": "round",
            transform: `rotate(${rot} ${cx} ${cy})`,
            opacity: (0.12 + Math.random() * 0.08).toFixed(2),
          })
        );
      }

      // 2 dashed curved shift arrows per side
      for (let i = 0; i < 2; i++) {
        const x1 = rnd(xMin, xMin + 60);
        const y1 = rnd(110 + i * 185, 215 + i * 185);
        const x2 = rnd(xMax - 65, xMax);
        const y2 = y1 + rnd(-45, 45);
        const cx1 = Math.round((x1 + x2) / 2);
        const cy1 = y1 + rnd(-55, 55);
        heroBg.appendChild(
          el("path", {
            d: `M${x1} ${y1} Q ${cx1} ${cy1}, ${x2} ${y2}`,
            stroke: "var(--accent)",
            "stroke-width": "1.8",
            "stroke-dasharray": "5 5",
            opacity: (0.18 + Math.random() * 0.1).toFixed(2),
          })
        );
        heroBg.appendChild(
          el("circle", {
            cx: x1,
            cy: y1,
            r: rnd(5, 8),
            fill: "var(--accent)",
            opacity: "0.18",
          })
        );
        heroBg.appendChild(
          el("path", {
            d: `M${x2 - 8} ${y2 - 5} L${x2 + 1} ${y2} L${x2 - 6} ${y2 + 6}`,
            stroke: "var(--accent)",
            "stroke-width": "1.8",
            "stroke-linecap": "round",
            "stroke-linejoin": "round",
            opacity: "0.24",
          })
        );
      }

      // 1 subtle dashed diff box per side
      heroBg.appendChild(
        el("rect", {
          x: rnd(xMin + 10, xMax - 125),
          y: rnd(200, 350),
          width: rnd(95, 135),
          height: rnd(24, 34),
          rx: 5,
          stroke: "var(--accent)",
          "stroke-width": "1.4",
          "stroke-dasharray": "4 4",
          opacity: "0.15",
        })
      );
    });
  }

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

  // Brand suffix cycle: Doc (blue) -> PDF (red) -> Image (green) -> Text (brown) -> Thing (black/text)
  const brandCycle = document.getElementById("brand-cycle");
  if (brandCycle && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const words = [
      { text: "Doc", cls: "" },
      { text: "PDF", cls: "is-pdf" },
      { text: "Image", cls: "is-image" },
      { text: "Text", cls: "is-text" },
      { text: "Thing", cls: "is-thing" },
    ];
    let idx = 0;
    setInterval(() => {
      brandCycle.classList.add("is-fade");
      setTimeout(() => {
        idx = (idx + 1) % words.length;
        brandCycle.textContent = words[idx].text;
        brandCycle.classList.remove("is-pdf", "is-image", "is-text", "is-thing", "is-fade");
        if (words[idx].cls) brandCycle.classList.add(words[idx].cls);
      }, 220);
    }, 2400);
  }

  // Cookie / Analytics consent banner (loads Cloudflare Web Analytics only after accept)
  function loadAnalytics() {
    if (document.querySelector('script[data-cf-beacon]')) return;
    const s = document.createElement("script");
    s.defer = true;
    s.src = "https://static.cloudflareinsights.com/beacon.min.js";
    s.setAttribute("data-cf-beacon", '{"token": "91749e548b8a43d1b1faf0f1b72ac8b8"}');
    document.body.appendChild(s);
  }

  const consent = getPref("dad_consent");
  if (consent === "accepted") {
    loadAnalytics();
  } else if (!consent) {
    const banner = document.createElement("aside");
    banner.className = "consent-banner";
    banner.setAttribute("role", "dialog");
    banner.setAttribute("aria-label", "Cookie consent");
    banner.innerHTML =
      `<p data-i18n="consent_text">${I18N[lang].consent_text}</p>` +
      `<div class="consent-actions">` +
      `<a href="privacy.html" style="margin-right:auto;font-size:12.5px;" data-i18n="consent_privacy">${I18N[lang].consent_privacy}</a>` +
      `<button type="button" class="btn btn-secondary" id="consent-min" data-i18n="consent_essential">${I18N[lang].consent_essential}</button>` +
      `<button type="button" class="btn btn-primary" id="consent-ok" data-i18n="consent_accept">${I18N[lang].consent_accept}</button>` +
      `</div>`;
    document.body.appendChild(banner);
    document.getElementById("consent-min")?.addEventListener("click", () => {
      setPref("dad_consent", "essential");
      banner.remove();
    });
    document.getElementById("consent-ok")?.addEventListener("click", () => {
      setPref("dad_consent", "accepted");
      loadAnalytics();
      banner.remove();
    });
  }

  applyI18n();
})();
