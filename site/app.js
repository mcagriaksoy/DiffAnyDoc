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
      nav_pricing: "Pricing",
      nav_contact: "Contact",
      hero_title: "Compare anything, even in different formats, orders, or wording.",
      hero_sub:
        "Match a Word draft against a scanned PDF, trace paragraphs that moved to another page, or inspect tables and images side by side, 100% offline.",
      cta_download: "Download",
      cta_features: "Explore Features",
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
      how_lead: "Drop any two files, review changes locally, and export a report.",
      step1_t: "Pick two files",
      step1_p: "Drop PDF, Word, Excel, scans, or code—even mixed formats.",
      step2_t: "Inspect differences",
      step2_p: "Review inline edits, page overlays, and moved blocks offline.",
      step3_t: "Merge or export",
      step3_p: "Merge line by line or save a PDF report / Word redline (.docx).",
      ai_def: "Qwen2.5-0.5B",
      ai_built: "Qwen3 / SmolLM2",
      ai_bilge: "Preparing",
      ai_cust: "GGUF / Ollama",
      aud1_t: "Legal & Compliance",
      aud1_p: "Check .docx drafts against signed or scanned .pdf contracts offline.",
      aud2_t: "Finance & Operations",
      aud2_p: "Spot changed numbers, dates, and merged cells in .xlsx and .csv.",
      aud3_t: "Engineering & QA",
      aud3_p: "Inspect scanned forms and drawings with X-Ray overlays and page marks.",
      aud4_t: "Developers & Writers",
      aud4_p: "Diff code, Markdown, folders, and office files in one native app.",
      feat_title: "Beyond plain text diffing",
      feat_lead:
        "Every format is parsed into a unified Document -> Page -> Block model, combining OCR, visual registration, shift-matching arrows, and local AI summaries.",
      f1_title: "Cross-Format Semantic & Table Diff",
      f1_badge: "PDF · DOCX · XLSX",
      f1_desc:
        "Compare a PDF against a Word document, or an Excel sheet against a CSV. Word-level inline highlights, table cell matching, and side-to-side line merging (→ / ←).",
      f1_meta: "Side-to-side merge (→ / ←) + live similarity score",
      f2_title: "Shift Arrows & Moved Blocks",
      f2_badge: "#1, #2 · ⇄ Arrows",
      f2_desc:
        "Moved or reordered blocks across pages are paired sequentially (#1, #2…) with connecting arrows instead of false delete/insert pairs. Switch cleanly between Off, Show boxes, and Show lines.",
      f2_meta: "Connecting shift arrows + 3-way overlay mode switch",
      f3_title: "Image PDF OCR & X-Ray Vision",
      f3_badge: "RapidOCR · X-Ray",
      f3_desc:
        "Image-only PDFs and scans are OCR'd automatically via embedded RapidOCR (ONNX). X-Ray Vision aligns shifted scans (±4 pt) and highlights removed ink in red and added ink in green.",
      f3_meta: "SHA-256 cached OCR + ±4 pt pixel-registered overlay",
      f4_title: "3-Way Diff, Redline DOCX & Reports",
      f4_badge: "SHA-256 · DOCX · PDF",
      f4_desc:
        "Byte-identical files short-circuit in 0 ms via SHA-256. Compare folders with risk CSV summaries, run 3-way merges, inspect metadata/hidden chars, and export Track Changes (.docx) or PDF reports.",
      f4_meta: "Multi-tab sessions + Track Changes redline export",
      f5_badge: "ONNX · 100 Languages",
      f5_title: "Semantic Paragraph Matching",
      f5_desc:
        "When a legal clause, policy, or technical requirement is rewritten with completely different words, classic diff tools show a noisy Delete + Insert. DiffAnyDoc pairs semantically equivalent paragraphs locally via ONNX (multilingual-e5-small) so you spot real obligations—not rephrasing noise.",
      f5_meta:
        "Use cases: Legal contract reviews · Compliance audits · Spec rewrites (EN/TR + 100 languages)",
      new_badge: "Optional · 100% Offline",
      new_ai_t: "Offline AI Summary",
      new_ai_p1:
        "Reviewing technical datasheets, supplier invoices, or long contracts? Local AI models inspect every changed line on your CPU and summarize what actually matters.",
      new_ai_p2:
        "Hover any changed row—even hex dumps, register tables, code, or legal clauses—to jump straight to its page box with ↗ Show on page or click ✨ Explain with AI for an instant offline explanation tailored to your field (Code, Datasheet, Legal, Marketing).",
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
      lbl_captcha: "Verification",
      captcha_err: "Incorrect answer. Please solve the math check and try again.",
      btn_send: "Send Message",
      direct_t: "Direct Channels",
      direct_p: "Prefer email or public issue tracking? Use the channels below.",
      direct_mail: "Email:",
      direct_bugs: "Bug reports:",
      direct_ent: "On-premise / air-gapped team licensing inquiries are answered directly.",
      maker_title: "Built independently by Mehmet Aksoy",
      maker_bio: "Created to compare NDA datasheets, contracts, and spreadsheets reliably without ever uploading sensitive files to the cloud.",
      foot_desc: "Local-first desktop & CLI document intelligence for PDF, Word, Excel, scans, and code, with built-in OCR, X-Ray overlays, and offline AI summaries.",
      sister_safepdf: "Companion tool by the same developer · Offline PDF tools",
      foot_product: "Product",
      foot_guides: "Guides",
      foot_legal: "Legal & Support",
      foot_privacy: "Privacy Policy",
      foot_terms: "Terms of Service",
      foot_eula: "EULA",
      foot_cookies: "Cookie Settings",
      foot_changelog: "Changelog",
      faq_title: "Frequently asked questions",
      faq_lead: "Quick answers about privacy, OCR, local AI, and licensing.",
      faq0_q: "Why should I use DiffAnyDoc when there are dozens of online diff tools?",
      faq0_a: "Most online diff tools upload your files to remote servers, struggle with scanned PDFs, and mark moved paragraphs as giant deletions. DiffAnyDoc runs 100% offline with zero uploads, compares mixed formats directly (such as Word vs. scanned PDF), connects moved clauses with numbered shift arrows (#1, #2), aligns shifted scans in X-Ray Vision, and summarizes changes locally on your CPU.",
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
      cl_100_1: "100% offline Ed25519 licensing (DADC-... keys) with Free ($0), Pro Annual ($29/year), and Pro Lifetime ($49 one-time) tiers plus inline Pro badges.",
      cl_100_2: "Compact browser-style two-row headerbar with inline stats and language selector moved into Settings.",
      cl_100_3: "Offline ONNX semantic paragraph matching, llamafile 0.10.7 update, and format-preserving .docx merge saving.",
      cl_100_4: "macOS .app / .dmg packaging target added alongside Windows (Installer + Portable) and Linux (AppImage + .tar.gz).",
      cl_100_5: "Large .docx speed & highlight fixes, enlarged merge arrows, and X-Ray/pdfium/font cache memory-leak fixes.",
      cl_100_6: "New real-world use-case guides (datasheet revisions, pre-signature contract checks, BOM vs. invoice audits), hardened Contact Worker, and click-to-reveal email protection.",
      cl_82_1: "Unsaved merge tracking with amber indicator, Save / Save As, and Unsaved Changes confirmation dialog.",
      cl_82_2: "Optional local LibreOffice / Word PDF preview with pixel-accurate diff box projection for .docx, .doc, .odt, and .rtf.",
      cl_82_3: "Consolidated View ▾ popover menu, one-click A ↔ B swap, Export ▾ menu, and font-metric A4 sheet pagination.",
      cl_81_1: "Local AI quick-prompt card for instant jumps from Pages & Diff / Text view into the AI summary.",
      cl_81_2: "Filtered diagonal PDF watermark glyphs, fixed unmoved footer shift flags, and improved visual registration thresholds.",
      cl_81_3: "Switched Windows portable build to clean onedir .zip (UPX disabled) with optional Authenticode signing to prevent antivirus false positives.",
      cl_80_1: "Unified default Pages & Diff workspace combining page thumbnails, side-by-side pages, and clickable Text Differences inspector.",
      cl_80_2: "Local-only Recent Comparisons history on the start screen (names, paths, similarity only; never contents).",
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
      guides_title: "Guides & Real-World Use Cases",
      guides_lead: "Real engineering, legal, and procurement workflows—and how DiffAnyDoc solves them locally without cloud uploads or lossy conversion.",
      guides_uc_heading: "Real-World Use Cases",
      guides_faq_heading: "Technical Deep Dives & Common Questions",
      uc1_t: "Instantly spotting datasheet revision changes (Rev A vs. Rev B)",
      uc1_p: "Catch silent voltage, dropout, pinout, and thermal derating edits across 200-page component PDFs in seconds before PCB tape-out.",
      uc1_page_t: "Instantly spotting datasheet revision changes before PCB tape-out",
      uc2_t: "Verifying contracts right before signing (Word draft vs. returned PDF)",
      uc2_p: "Compare your approved .docx directly against the counterparty's \"clean\" signature PDF to expose altered caps, payment terms, or deleted carve-outs.",
      uc2_page_t: "Final contract verification before signing: Word draft vs. returned PDF",
      uc3_t: "Auditing supplier BOMs & quotes against PDF invoices (.xlsx vs. .pdf)",
      uc3_p: "Match Excel purchase orders against supplier PDF invoices cell by cell to catch silent unit-price creep, MOQ bumps, and unapproved surcharges.",
      uc3_page_t: "Auditing supplier quotes, BOM spreadsheets & PDF invoices before payment",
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
      g6_t: "Why you should never upload confidential PDFs to online tools",
      g6_p: "NDAs, supplier datasheets, and invoices risk server logs and third-party retention online. Keep every byte strictly offline on your own machine.",
      guide_priv_t: "Why you should never upload confidential PDFs to online diff tools",
      read_guide: "Read guide",
      consent_text: "We store theme/language preferences locally and only load privacy-friendly Cloudflare Web Analytics if you accept.",
      consent_essential: "Essential Only",
      consent_accept: "Accept",
      consent_privacy: "Privacy Policy",
      consent_manage: "Change Cookie Settings",
      dl_title: "Download DiffAnyDoc",
      dl_lead: "Standalone desktop builds and source installation. Everything runs locally with zero telemetry.",
      dl_available: "Available · {ver}",
      dl_win_desc: "Standalone installer (.exe) and portable archive (.zip) with embedded RapidOCR and Edge WebView2 shell.",
      dl_win_btn: "Download Installer (.exe)",
      dl_win_zip: "Portable (.zip)",
      dl_vt_link: "VirusTotal Report ↗",
      dl_winget: "winget: mcagriaksoy.DiffAnyDoc",
      dl_lin_desc: "AppImage and .tar.gz bundles for x86_64 desktops (GNOME, Cinnamon, KDE). Or install system GTK bindings for source runs:",
      dl_lin_btn: "Download AppImage",
      dl_lin_tar: "Archive (.tar.gz)",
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
      reveal_email: "Click to reveal email",
      form_sending: "Sending...",
      form_sent: "Message sent. Thank you!",
      form_mailto: "Opening your email client...",
      form_fast: "Please wait a few seconds before submitting.",
      form_spam: "Please remove excessive links from your message.",
      form_rate: "Too many messages sent recently. Please try again in a few minutes.",
      form_err: "Could not send message. Please try again or reveal our direct email.",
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
      nav_pricing: "Fiyatlar",
      nav_contact: "İletişim",
      hero_title: "Farklı format, sıra veya ifadede olsa bile her şeyi karşılaştırın.",
      hero_sub:
        "Bir Word taslağını taranmış PDF ile eşleştirin, başka sayfaya kayan paragrafları oklarla izleyin veya tablolarla görselleri yan yana inceleyin, %100 çevrimdışı.",
      cta_download: "İndir",
      cta_features: "Özellikleri Gör",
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
      how_lead: "İki dosyayı bırakın, farkları yerel olarak inceleyin ve rapor alın.",
      step1_t: "İki dosya seçin",
      step1_p: "PDF, Word, Excel, tarama veya kod bırakın—farklı formatlar dahil.",
      step2_t: "Farkları inceleyin",
      step2_p: "Satır içi değişiklikleri, sayfa bindirmelerini ve taşınan blokları çevrimdışı görün.",
      step3_t: "Birleştirin veya dışa aktarın",
      step3_p: "Satır satır birleştirin ya da PDF raporu / Word redline (.docx) kaydedin.",
      ai_def: "Qwen2.5-0.5B",
      ai_built: "Qwen3 / SmolLM2",
      ai_bilge: "Hazırlanıyor",
      ai_cust: "GGUF / Ollama",
      aud1_t: "Hukuk & Uyumluluk",
      aud1_p: ".docx taslaklarını imzalı veya taranmış .pdf sözleşmelerle çevrimdışı karşılaştırın.",
      aud2_t: "Finans & Operasyon",
      aud2_p: ".xlsx ve .csv dosyalarındaki değişen rakamları, tarihleri ve birleşik hücreleri yakalayın.",
      aud3_t: "Mühendislik & Kalite",
      aud3_p: "Taranmış form ve çizimleri X-Ray bindirmesi ve sayfa işaretlemeyle inceleyin.",
      aud4_t: "Geliştiriciler & Yazarlar",
      aud4_p: "Kod, Markdown, klasör ve ofis belgelerini tek yerel uygulamada karşılaştırın.",
      feat_title: "Düz metin karşılaştırmanın ötesinde",
      feat_lead:
        "Her format ortak Document -> Page -> Block modeline dönüştürülür: OCR, görsel hizalama, kayma okları ve yerel AI özetleri tek yerde.",
      f1_title: "Çapraz Format Anlamsal & Tablo Farkı",
      f1_badge: "PDF · DOCX · XLSX",
      f1_desc:
        "Bir PDF dosyasını Word belgesiyle veya Excel tablosunu CSV ile karşılaştırın. Kelime bazlı vurgulama, tablo hücresi eşleştirme ve karşılıklı satır birleştirme (→ / ←) sunar.",
      f1_meta: "Karşılıklı satır birleştirme (→ / ←) + anlık benzerlik skoru",
      f2_title: "Kayma Okları & Taşınan Bloklar",
      f2_badge: "#1, #2 · ⇄ Oklar",
      f2_desc:
        "Sayfalar arası yeri değişen veya sırası kayan bloklar sahte silme/ekleme yerine numaralı oklarla (#1, #2…) bağlanır. Kapalı, Kutular ve Çizgiler modları arasında tek tıkla geçin.",
      f2_meta: "Bağlantılı kayma okları + 3 konumlu overlay anahtarı",
      f3_title: "Resim PDF OCR & X-Ray Görünümü",
      f3_badge: "RapidOCR · X-Ray",
      f3_desc:
        "Resim/taranmış PDF'ler gömülü RapidOCR (ONNX) ile otomatik okunur. X-Ray modu tarayıcı kaymalarını (±4 pt) hizalar; silinen mürekkebi kırmızı, eklenen mürekkebi yeşil gösterir.",
      f3_meta: "SHA-256 önbellekli OCR + ±4 pt piksel hizalı bindirme",
      f4_title: "3-Yönlü Fark, Redline DOCX & Raporlar",
      f4_badge: "SHA-256 · DOCX · PDF",
      f4_desc:
        "Bayt düzeyinde aynı dosyalar SHA-256 ile 0 ms'de atlanır. Klasör risk CSV özeti alın, 3-yönlü karşılaştırma yapın, metadata/gizli karakterleri denetleyin ve Track Changes (.docx) veya PDF raporu alın.",
      f4_meta: "Çoklu sekme oturumları + Track Changes .docx dışa aktarma",
      f5_badge: "ONNX · 100 Dil",
      f5_title: "Anlamsal Paragraf Eşleştirme",
      f5_desc:
        "Bir sözleşme maddesi, şirket politikası veya teknik şartname tamamen farklı kelimelerle yeniden yazıldığında klasik fark araçları bunu ilgisiz bir Silme + Ekleme gibi gösterir. DiffAnyDoc, yerel ONNX motoru (multilingual-e5-small) ile anlamca aynı paragrafları otomatik eşleştirir.",
      f5_meta:
        "Kullanım alanları: Sözleşme & hukuk incelemesi · Uyum denetimleri · Şartname revizyonları (TR/EN + 100 dil)",
      new_badge: "İsteğe Bağlı · %100 Çevrimdışı",
      new_ai_t: "Çevrimdışı AI Özeti",
      new_ai_p1:
        "Teknik veri sayfalarını (datasheet), tedarikçi faturalarını veya uzun sözleşmeleri mi inceliyorsunuz? Yerel AI modelleri değişen her satırı CPU'nuzda inceleyip önemli farkları özetler.",
      new_ai_p2:
        "Değişen herhangi bir satırda — hex dökümleri, register tabloları, kod veya sözleşme maddeleri dahil — ↗ Sayfada göster ile doğrudan belgedeki yerine zıplayın veya ✨ AI ile açıkla ile alanınıza (Kodlama, Datasheet, Hukuk, Pazarlama) özel anında çevrimdışı açıklama alın.",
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
      lbl_captcha: "Doğrulama",
      captcha_err: "Hatalı yanıt. Lütfen doğrulama işlemini tekrar yanıtlayın.",
      btn_send: "Mesaj Gönder",
      direct_t: "Doğrudan Kanallar",
      direct_p: "E-posta veya GitHub üzerinden ulaşmayı tercih ederseniz:",
      direct_mail: "E-posta:",
      direct_bugs: "Hata bildirimi:",
      direct_ent: "Kurum içi / internetsiz (air-gapped) ekip lisans talepleri doğrudan yanıtlanır.",
      maker_title: "Mehmet Aksoy tarafından bağımsız olarak geliştirildi",
      maker_bio: "NDA datasheet'leri, sözleşmeleri ve tabloları buluta yüklemeden güvenle karşılaştırmak için oluşturuldu.",
      foot_desc: "PDF, Word, Excel, tarama ve kod dosyaları için yerel öncelikli masaüstü ve CLI belge analizi, dahili OCR, X-Ray bindirmesi ve çevrimdışı AI özetleriyle.",
      sister_safepdf: "Aynı geliştiricinin diğer aracı · Çevrimdışı PDF araçları",
      foot_product: "Ürün",
      foot_guides: "Rehberler",
      foot_legal: "Yasal & Destek",
      foot_privacy: "Gizlilik Politikası",
      foot_terms: "Kullanım Koşulları",
      foot_eula: "EULA",
      foot_cookies: "Çerez Tercihleri",
      foot_changelog: "Sürüm Notları",
      faq_title: "Sıkça sorulan sorular",
      faq_lead: "Gizlilik, OCR, yerel yapay zeka ve lisanslama hakkında kısa yanıtlar.",
      faq0_q: "İnternette onlarca diff aracı varken neden DiffAnyDoc kullanmalıyım?",
      faq0_a: "Çevrimiçi araçların çoğu belgelerinizi uzak sunuculara yükler, taranmış PDF'lerde zorlanır ve yeri değişen paragrafları komple silindi/eklendi gösterir. DiffAnyDoc sıfır yüklemeyle %100 çevrimdışı çalışır; farklı formatları doğrudan karşılaştırır (ör. Word ile taranmış PDF), taşınan maddeleri numaralı kayma oklarıyla (#1, #2) bağlar, tarama kaymalarını X-Ray ile hizalar ve değişiklikleri yerel CPU üzerinde özetler.",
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
      cl_100_1: "%100 çevrimdışı Ed25519 lisanslama (DADC-... anahtarları), Ücretsiz ($0), Pro Yıllık ($29/yıl) ve Pro Ömür Boyu ($49 tek seferlik) planları ile satır içi Pro rozetleri.",
      cl_100_2: "İstatistikleri satır içinde gösteren kompakt tarayıcı tarzı iki satırlı üst çubuk ve Ayarlar içine taşınan dil seçici.",
      cl_100_3: "Çevrimdışı ONNX anlamsal paragraf eşleştirme, llamafile 0.10.7 güncellemesi ve biçim koruyarak .docx kaydetme.",
      cl_100_4: "Windows (Kurulum + Taşınabilir) ve Linux (AppImage + .tar.gz) yanına macOS .app / .dmg paketleme hedefi eklendi.",
      cl_100_5: "Büyük .docx dosyalarında hız ve kelime vurgulama düzeltmeleri, büyütülen birleştirme okları ve X-Ray/pdfium/font önbellek bellek sızıntısı gidermeleri.",
      cl_100_6: "Yeni gerçek kullanım senaryosu rehberleri (datasheet revizyonu, imza öncesi sözleşme kontrolü, BOM ve fatura denetimi), güçlendirilmiş İletişim Worker'ı ve tıklayıp gösterme e-posta koruması.",
      cl_82_1: "Kaydedilmemiş birleştirme takibi, sarı gösterge, Kaydet / Farklı Kaydet ve onay penceresi.",
      cl_82_2: ".docx, .doc, .odt ve .rtf için isteğe bağlı yerel LibreOffice / Word PDF önizlemesi ve piksel hassasiyetinde kutu projeksiyonu.",
      cl_82_3: "Birleştirilmiş View ▾ açılır menüsü, tek tık A ↔ B yer değiştirme, Export ▾ menüsü ve font ölçülü A4 sayfalama.",
      cl_81_1: "Sayfalar / Metin görünümünden AI özetine tek tıkla geçiş sağlayan hızlı Yerel AI kartı.",
      cl_81_2: "Çapraz PDF filigran karakterlerini filtreleme, sabit altbilgi kayma uyarılarını düzeltme ve daha sıkı görsel hizalama eşikleri.",
      cl_81_3: "Windows antivirüs yanlış alarmlarını önlemek için UPX kapalı onedir .zip paketleme ve isteğe bağlı Authenticode imzalama.",
      cl_80_1: "Sol sayfa küçük resimleri, ortada yan yana sayfalar ve sağda tıklanabilir Metin Farkları panelini birleştiren Pages & Diff çalışma alanı.",
      cl_80_2: "Başlangıç ekranında yalnızca yerel Son Karşılaştırmalar geçmişi (sadece ad, yol ve benzerlik; içerik asla saklanmaz).",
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
      guides_title: "Rehberler ve Gerçek İş Senaryoları",
      guides_lead: "Mühendislik, hukuk ve satınalma ekiplerinin gerçek belge karşılaştırma senaryoları ve DiffAnyDoc'un buluta yüklemeden sunduğu çözümler.",
      guides_uc_heading: "Gerçek İş Senaryoları",
      guides_faq_heading: "Teknik Rehberler ve Sıkça Sorulan Sorunlar",
      uc1_t: "Datasheet versiyon farklarını anında görüntüleme (Rev A vs. Rev B)",
      uc1_p: "200 sayfalık donanım datasheet PDF'lerinde sessizce değişen voltaj, dropout, pinout ve sıcaklık (derating) limitlerini PCB üretime gitmeden saniyeler içinde yakalayın.",
      uc1_page_t: "PCB üretime gitmeden önce datasheet revizyon farklarını anında yakalama",
      uc2_t: "İmzaya gitmeden önce sözleşme son kontrolü (Word taslağı vs. gelen PDF)",
      uc2_p: "Onayladığınız .docx taslağını karşı taraftan \"imzaya hazır\" diye gelen PDF ile doğrudan kıyaslayarak değişen vade, tazminat limiti veya silinen maddeleri görün.",
      uc2_page_t: "İmza öncesi son sözleşme kontrolü: Onaylı Word taslağı vs. gelen PDF",
      uc3_t: "Tedarikçi teklifi / BOM tablosu ile PDF fatura denetimi (.xlsx vs. .pdf)",
      uc3_p: "Excel satınalma siparişlerini (.xlsx) tedarikçi PDF faturalarıyla hücre hücre eşleştirip gizli birim fiyat artışlarını, adet farklarını ve ek ücretleri yakalayın.",
      uc3_page_t: "Ödeme öncesi tedarikçi teklifi, BOM tablosu ve PDF fatura fiyat denetimi",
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
      g6_t: "Gizli PDF'leri neden asla çevrimiçi diff sitelerine yüklememelisiniz?",
      g6_p: "NDA sözleşmeleri, datasheet ve faturalar çevrimiçi sitelerde sunucu logu ve üçüncü parti riski taşır. Her bayt kendi bilgisayarınızda çevrimdışı kalsın.",
      guide_priv_t: "Gizli PDF'leri neden asla çevrimiçi diff araçlarına yüklememelisiniz?",
      read_guide: "Rehberi oku",
      consent_text: "Tema ve dil tercihinizi tarayıcınızda saklıyoruz; çerezsiz Cloudflare Web Analytics yalnızca onay verirseniz yüklenir.",
      consent_essential: "Sadece Zorunlu",
      consent_accept: "Kabul Et",
      consent_privacy: "Gizlilik Politikası",
      consent_manage: "Çerez Tercihlerini Değiştir",
      dl_title: "DiffAnyDoc İndir",
      dl_lead: "Bağımsız masaüstü paketleri ve kaynaktan kurulum. Her şey sıfır telemetri ile yerel olarak çalışır.",
      dl_available: "Yayında · {ver}",
      dl_win_desc: "Gömülü RapidOCR ve Edge WebView2 arayüzüyle tek dosya kurulum (.exe) ve taşınabilir arşiv (.zip).",
      dl_win_btn: "Kurulumu İndir (.exe)",
      dl_win_zip: "Taşınabilir (.zip)",
      dl_vt_link: "VirusTotal Raporu ↗",
      dl_winget: "winget: mcagriaksoy.DiffAnyDoc",
      dl_lin_desc: "x86_64 masaüstleri (GNOME, Cinnamon, KDE) için AppImage ve .tar.gz paketleri. Kaynaktan çalıştırmak için sistem GTK paketleri:",
      dl_lin_btn: "AppImage İndir",
      dl_lin_tar: "Arşiv (.tar.gz)",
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
      reveal_email: "E-postayı göster",
      form_sending: "Gönderiliyor...",
      form_sent: "Mesajınız iletildi. Teşekkürler!",
      form_mailto: "E-posta istemciniz açılıyor...",
      form_fast: "Lütfen göndermeden önce birkaç saniye bekleyin.",
      form_spam: "Lütfen mesajınızdaki fazla bağlantıları kaldırın.",
      form_rate: "Kısa sürede çok fazla mesaj gönderildi. Lütfen birkaç dakika sonra tekrar deneyin.",
      form_err: "Gönderilemedi. Lütfen tekrar deneyin veya doğrudan e-posta butonunu kullanın.",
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
  let latestVersion = "v1.0.0";
  let latestAssets = {};

  function applyVersion() {
    document.querySelectorAll("[data-app-version], .footer-bottom .mono").forEach((el) => {
      if (/^v?\d+\.\d+/.test(el.textContent.trim()) || el.hasAttribute("data-app-version")) {
        el.textContent = latestVersion;
      }
    });
    document.querySelectorAll("[data-dl-asset]").forEach((el) => {
      const key = el.getAttribute("data-dl-asset");
      if (key && latestAssets[key]) {
        el.setAttribute("href", latestAssets[key]);
      }
    });
  }

  function applyI18n() {
    const dict = I18N[lang];
    document.documentElement.lang = lang;
    if (document.getElementById("showcase-img")) {
      document.title = dict.page_title;
    }
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (dict[key] !== undefined) {
        el.textContent = dict[key].replace("{ver}", latestVersion);
      }
    });
    const langBtn = document.getElementById("lang-toggle");
    if (langBtn) langBtn.textContent = lang === "en" ? "TR" : "EN";
    applyVersion();
    updateCaption();
  }

  // Fetch latest published release version & direct asset URLs dynamically from GitHub Releases (cached 15 min)
  (function fetchLatestVersion() {
    const CACHE_KEY = "dad_latest_ver";
    const CACHE_ASSETS = "dad_latest_assets";
    const CACHE_TS = "dad_latest_ts";
    const TTL_MS = 15 * 60 * 1000;
    try {
      const cached = sessionStorage.getItem(CACHE_KEY);
      const cachedAssets = sessionStorage.getItem(CACHE_ASSETS);
      const ts = Number(sessionStorage.getItem(CACHE_TS) || 0);
      if (cached && Date.now() - ts < TTL_MS) {
        latestVersion = cached;
        if (cachedAssets) latestAssets = JSON.parse(cachedAssets);
        applyI18n();
        return;
      }
    } catch {
      /* ignore storage restrictions */
    }
    fetch("https://api.github.com/repos/mcagriaksoy/DiffAnyDoc/releases/latest", {
      headers: { Accept: "application/vnd.github+json" },
    })
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (!data || !data.tag_name) return;
        const tag = String(data.tag_name).trim();
        if (!/^v?\d+\.\d+/.test(tag)) return;
        latestVersion = tag.startsWith("v") ? tag : `v${tag}`;
        const map = {};
        for (const a of data.assets || []) {
          const n = String(a.name || "").toLowerCase();
          const u = a.browser_download_url;
          if (!u) continue;
          if (n.endsWith("installer.exe")) map["win-installer"] = u;
          else if (n.endsWith("portable.zip")) map["win-portable"] = u;
          else if (n === "sha256sums.txt") map["win-sha"] = u;
          else if (n.endsWith(".appimage")) map["lin-appimage"] = u;
          else if (n.includes("linux") && n.endsWith(".tar.gz")) map["lin-tar"] = u;
        }
        latestAssets = map;
        try {
          sessionStorage.setItem(CACHE_KEY, latestVersion);
          sessionStorage.setItem(CACHE_ASSETS, JSON.stringify(map));
          sessionStorage.setItem(CACHE_TS, String(Date.now()));
        } catch {
          /* ignore */
        }
        applyI18n();
      })
      .catch(() => {
        /* keep static fallback version & links */
      });
  })();

  function updateCaption() {
    const cap = document.getElementById("showcase-caption");
    const view = VIEWS[currentView];
    if (cap && view) cap.textContent = I18N[lang][view.capKey];
  }

  // Theme handling (light/white by default unless user explicitly selects dark)
  const MOON_SVG =
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>';
  const SUN_SVG =
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/></svg>';

  function applyTheme(theme) {
    if (theme === "dark" || theme === "light") {
      document.documentElement.setAttribute("data-theme", theme);
      document.documentElement.style.colorScheme = theme;
      setPref("dad_theme", theme);
    }
    const btn = document.getElementById("theme-toggle");
    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    if (btn) btn.innerHTML = isDark ? SUN_SVG : MOON_SVG;
  }

  const savedTheme = getPref("dad_theme");
  if (savedTheme === "dark" || savedTheme === "light") applyTheme(savedTheme);
  else applyTheme("light");

  document.getElementById("theme-toggle")?.addEventListener("click", () => {
    const currentlyDark = document.documentElement.getAttribute("data-theme") === "dark";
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

  // Click-to-reveal email buttons (keeps plain email out of HTML & JS source)
  document.querySelectorAll("[data-email-reveal]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const u = btn.getAttribute("data-u") || "";
      const d = btn.getAttribute("data-d") || "";
      const t = btn.getAttribute("data-t") || "";
      if (!u || !d || !t) return;
      const addr = [u, [d, t].join(".")].join(String.fromCharCode(64));

      const wrap = document.createElement("span");
      wrap.className = "revealed-mail";

      const link = document.createElement("a");
      link.href = `mailto:${addr}`;
      link.textContent = addr;

      const copyMailBtn = document.createElement("button");
      copyMailBtn.type = "button";
      copyMailBtn.className = "copy-btn";
      copyMailBtn.textContent = I18N[lang].copy;
      copyMailBtn.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(addr);
          copyMailBtn.textContent = I18N[lang].copied;
          setTimeout(() => {
            copyMailBtn.textContent = I18N[lang].copy;
          }, 1400);
        } catch {
          /* ignore clipboard restriction */
        }
      });

      wrap.appendChild(link);
      wrap.appendChild(copyMailBtn);
      btn.replaceWith(wrap);
    });
  });

  // Contact form with server-signed HMAC math challenge + 3s time-trap + honeypot
  const contactForm = document.getElementById("contact-form");
  const formStatus = document.getElementById("form-status");
  const captchaQ = document.getElementById("captcha-question");
  const captchaInput = document.getElementById("c-captcha");
  const captchaRefresh = document.getElementById("captcha-refresh");
  let captchaExpected = null;
  let captchaToken = "";
  let challengeIssuedAt = Date.now();

  async function generateCaptcha() {
    if (!captchaQ) return;
    if (captchaInput) captchaInput.value = "";
    const endpoint = contactForm?.getAttribute("data-endpoint")?.trim();
    if (endpoint) {
      try {
        captchaQ.textContent = "…";
        const res = await fetch(`${endpoint.replace(/\/$/, "")}/challenge`, {
          method: "GET",
          headers: { Accept: "application/json" },
        });
        if (res.ok) {
          const payload = await res.json();
          if (payload.ok && payload.question && payload.token) {
            captchaQ.textContent = payload.question;
            captchaToken = payload.token;
            captchaExpected = null;
            challengeIssuedAt = Date.now();
            return;
          }
        }
      } catch {
        /* fallback to local question if offline */
      }
    }
    const a = 2 + Math.floor(Math.random() * 8);
    const b = 1 + Math.floor(Math.random() * 9);
    captchaExpected = a + b;
    captchaToken = "";
    challengeIssuedAt = Date.now();
    captchaQ.textContent = `${a} + ${b} = ?`;
  }

  function setFormStatus(msg, kind) {
    if (!formStatus) return;
    formStatus.textContent = msg;
    formStatus.classList.remove("is-error", "is-ok");
    if (kind === "error") formStatus.classList.add("is-error");
    else if (kind === "ok") formStatus.classList.add("is-ok");
  }

  if (contactForm) {
    generateCaptcha();
  }
  captchaRefresh?.addEventListener("click", () => {
    generateCaptcha();
    setFormStatus("", null);
    captchaInput?.focus();
  });

  contactForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const data = new FormData(contactForm);
    // Honeypot check
    if (String(data.get("_hp") || "").trim() !== "") return;

    // 3-second client time-trap (also enforced cryptographically on Worker)
    if (Date.now() - challengeIssuedAt < 3000) {
      setFormStatus(I18N[lang].form_fast, "error");
      return;
    }

    // Local fallback captcha check when no server token is active
    if (captchaInput && captchaExpected !== null && !captchaToken) {
      const userAnswer = parseInt(captchaInput.value.trim(), 10);
      if (Number.isNaN(userAnswer) || userAnswer !== captchaExpected) {
        setFormStatus(I18N[lang].captcha_err, "error");
        generateCaptcha();
        captchaInput.focus();
        return;
      }
    }

    const endpoint = contactForm.getAttribute("data-endpoint")?.trim();
    if (!endpoint) {
      const subject = encodeURIComponent(`[DiffAnyDoc] ${data.get("topic")}`);
      const body = encodeURIComponent(
        `Name: ${data.get("name")}\nEmail: ${data.get("email")}\n\n${data.get("message")}`
      );
      const fallbackAddr = ["contact", ["diffanydoc", "com"].join(".")].join(String.fromCharCode(64));
      setFormStatus(I18N[lang].form_mailto, "ok");
      generateCaptcha();
      window.location.href = `mailto:${fallbackAddr}?subject=${subject}&body=${body}`;
      return;
    }
    const submitBtn = contactForm.querySelector('button[type="submit"]');
    try {
      if (submitBtn) submitBtn.disabled = true;
      setFormStatus(I18N[lang].form_sending, null);
      if (captchaToken) data.set("captcha_token", captchaToken);
      const res = await fetch(endpoint, {
        method: "POST",
        headers: { Accept: "application/json" },
        body: data,
      });
      if (res.status === 429) {
        setFormStatus(I18N[lang].form_rate, "error");
        return;
      }
      if (!res.ok) {
        const errBody = await res.json().catch(() => ({}));
        if (errBody.code === "TOO_FAST") {
          setFormStatus(I18N[lang].form_fast, "error");
          return;
        }
        if (errBody.code === "SPAM_CONTENT") {
          setFormStatus(I18N[lang].form_spam, "error");
          return;
        }
        if (
          errBody.code === "WRONG_ANSWER_OR_SIGNATURE" ||
          errBody.code === "INVALID_ANSWER" ||
          errBody.code === "EXPIRED" ||
          errBody.code === "MISSING_CHALLENGE"
        ) {
          setFormStatus(I18N[lang].captcha_err, "error");
          await generateCaptcha();
          captchaInput?.focus();
          return;
        }
        throw new Error("request failed");
      }
      contactForm.reset();
      await generateCaptcha();
      setFormStatus(I18N[lang].form_sent, "ok");
    } catch {
      setFormStatus(I18N[lang].form_err, "error");
    } finally {
      if (submitBtn) submitBtn.disabled = false;
    }
  });

  // Brand suffix cycle: Doc (blue) -> PDF (red) -> Image (green) -> Text (brown) -> Thing (black/text)
  const brandNodes = document.querySelectorAll(".brand-accent");
  if (brandNodes.length > 0) {
    const words = [
      { text: "Doc", cls: "" },
      { text: "PDF", cls: "is-pdf" },
      { text: "Image", cls: "is-image" },
      { text: "Text", cls: "is-text" },
      { text: "Thing", cls: "is-thing" },
    ];
    let idx = 0;
    setInterval(() => {
      brandNodes.forEach((n) => n.classList.add("is-fade"));
      setTimeout(() => {
        idx = (idx + 1) % words.length;
        brandNodes.forEach((n) => {
          n.textContent = words[idx].text;
          n.classList.remove("is-pdf", "is-image", "is-text", "is-thing", "is-fade");
          if (words[idx].cls) n.classList.add(words[idx].cls);
        });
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

  function showConsentBanner() {
    document.querySelector(".consent-banner")?.remove();
    const banner = document.createElement("aside");
    banner.className = "consent-banner";
    banner.setAttribute("role", "dialog");
    banner.setAttribute("aria-label", "Cookie consent");
    banner.innerHTML =
      `<p data-i18n="consent_text">${I18N[lang].consent_text}</p>` +
      `<div class="consent-actions">` +
      `<a href="${ASSET_PREFIX}privacy.html" style="margin-right:auto;font-size:12.5px;" data-i18n="consent_privacy">${I18N[lang].consent_privacy}</a>` +
      `<button type="button" class="btn btn-secondary" id="consent-min" data-i18n="consent_essential">${I18N[lang].consent_essential}</button>` +
      `<button type="button" class="btn btn-primary" id="consent-ok" data-i18n="consent_accept">${I18N[lang].consent_accept}</button>` +
      `</div>`;
    document.body.appendChild(banner);
    document.getElementById("consent-min")?.addEventListener("click", () => {
      setPref("dad_consent", "essential");
      document.querySelector('script[data-cf-beacon]')?.remove();
      banner.remove();
    });
    document.getElementById("consent-ok")?.addEventListener("click", () => {
      setPref("dad_consent", "accepted");
      loadAnalytics();
      banner.remove();
    });
  }

  document.querySelectorAll("[data-cookie-settings]").forEach((btn) => {
    btn.addEventListener("click", (e) => {
      e.preventDefault();
      showConsentBanner();
    });
  });

  const consent = getPref("dad_consent");
  if (consent === "accepted") {
    loadAnalytics();
  } else if (!consent) {
    showConsentBanner();
  }

  applyI18n();
})();
