# Third-Party Open Source Software Notices

DiffAnyDoc incorporates, bundles, or optionally downloads the following third-party open-source components under their respective commercial-friendly permissive licenses. **None of the included dependencies use copyleft (`GPL`, `AGPL`) licenses.**

---

### 1. RapidOCR (`rapidocr-onnxruntime`) & ONNX Runtime
- **License**: Apache-2.0 (`RapidOCR`) / MIT (`onnxruntime`)
- **Purpose**: Embedded offline Optical Character Recognition (OCR) engine for scanned PDFs and images.
- **Copyright**: (c) RapidAI / RapidOCR Contributors; (c) Microsoft Corporation.
- **Notice**: Licensed under the Apache License, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

### 2. Mozilla Builders `llamafile` / `llama.cpp` / Cosmopolitan Libc
- **License**: Apache-2.0 (`llamafile`), MIT (`llama.cpp`), ISC (`Cosmopolitan Libc`)
- **Purpose**: Optional on-demand local CPU inference server for offline semantic document comparison.
- **Copyright**: (c) Mozilla Corporation, Justine Tunney, Georgi Gerganov, and contributors.
- **Notice**: Licensed under the Apache License, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

### 3. Qwen2.5 & Qwen3 Instruct GGUF Models (`Qwen2.5-0.5B-Instruct`, `Qwen2.5-1.5B-Instruct`, `Qwen3-0.6B`)
- **License**: Apache-2.0
- **Purpose**: Optional user-downloaded local language models for offline semantic diff summarization.
- **Copyright**: (c) Alibaba Cloud / Qwen Team. Quantized GGUF distributions by Qwen and Bartowski.
- **Notice**: Licensed under the Apache License, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

### 4. SmolLM2 Instruct GGUF Models (`SmolLM2-135M-Instruct`, `SmolLM2-360M-Instruct`)
- **License**: Apache-2.0
- **Purpose**: Optional ultra-compact local language models for offline semantic diff summarization.
- **Copyright**: (c) Hugging Face Inc. Quantized GGUF distributions by Bartowski.
- **Notice**: Licensed under the Apache License, Version 2.0 (http://www.apache.org/licenses/LICENSE-2.0).

### 5. pdfplumber & pdfminer.six
- **License**: MIT
- **Purpose**: PDF text, character bounding boxes, font metadata, and ruled table extraction.
- **Copyright**: (c) Jeremy Singer-Vine and contributors; (c) Yusuke Shinyama and contributors.
- **Notice**: Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files to deal in the Software without restriction under the MIT License.

### 6. pypdfium2 & PDFium
- **License**: Apache-2.0 / BSD-3-Clause
- **Purpose**: High-performance PDF page rasterization and PDF report generation.
- **Copyright**: (c) pypdfium2-team; (c) Google LLC / PDFium Authors.

### 7. Pillow (PIL Fork)
- **License**: HPND / MIT-CMU
- **Purpose**: Image processing, pixel registration, color matrix diffing, and X-Ray composite rasterization.
- **Copyright**: (c) 1997-2011 by Secret Labs AB, 1995-2011 by Fredrik Lundh, 2010-present by Jeffrey A. Clark and contributors.

### 8. FastAPI / Starlette / Uvicorn / python-multipart
- **License**: MIT / BSD-3-Clause / Apache-2.0
- **Purpose**: Local API server and static UI asset dispatch.
- **Copyright**: (c) Sebastián Ramírez (Tiangolo), Encode OSS Ltd, Andrew Dunham, and contributors.

### 9. pywebview
- **License**: BSD-3-Clause
- **Purpose**: Native OS webview desktop window wrapper (WebKit2GTK / Edge WebView2 / Cocoa WebKit).
- **Copyright**: (c) 2014-present Roman Sakno and contributors.

### 10. Python Standard Library
- **License**: Python Software Foundation (PSF) License
- **Purpose**: Core runtime and zero-dependency OOXML/ODF/OLE2/RTF parsers.

### 11. Multilingual-E5-Small (ONNX), Hugging Face `tokenizers` & NumPy
- **License**: MIT (`intfloat/multilingual-e5-small`), Apache-2.0 (`tokenizers`), BSD-3-Clause (`numpy`)
- **Purpose**: Optional offline semantic paragraph matching across 100+ languages (including Turkish and English) via ONNX Runtime.
- **Copyright**: (c) Microsoft / intfloat contributors; (c) Hugging Face Inc.; (c) NumPy Developers.

### 12. LiquidAI `LFM2-350M` (GGUF)
- **License**: LFM Open License v1.0 (`LFM-1.0`)
- **Purpose**: Optional ultra-lightweight local language model preset for offline text diff explanations.
- **Copyright**: (c) Liquid AI, Inc.

### 13. TÜBİTAK BİLGEM BİLGE (`BILGEM-AI/Bilge-embedding-1B`)
- **License**: TÜBİTAK Bilge Community License (`bilge-community-1.0`)
- **Purpose**: Optional Turkish semantic embedding model (`https://huggingface.co/BILGEM-AI/Bilge-embedding-1B`) supported via user-supplied local ONNX weights.
- **Copyright**: (c) TÜBİTAK BİLGEM (Bilişim ve Bilgi Güvenliği İleri Teknolojiler Araştırma Merkezi).
- **Attribution Notice**: **Built with Bilge — https://bilge.gov.tr/license** (*Bilge ile geliştirilmiştir — https://bilge.gov.tr/license*).
- **Trademark & No-Endorsement Notice**: DiffAnyDoc is an independent commercial product and is not affiliated with, sponsored by, or endorsed by TÜBİTAK or TÜBİTAK BİLGEM. Model weights are hosted on Hugging Face under the TÜBİTAK Bilge Community License (`bilge-community-1.0`, Apache-2.0 base + Part I Additional Terms) and are not bundled with DiffAnyDoc; users must review and accept the license terms on Hugging Face before downloading or converting the weights.
