# Setup Reference — System Dependencies for LiteParse

## Node.js (Required)

LiteParse CLI requires Node.js >= 18.

```bash
# Check version
node --version

# Install via nvm (recommended)
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.7/install.sh | bash
nvm install 20
nvm use 20

# Then install LiteParse
npm i -g @llamaindex/liteparse
lit --version
```

---

## LibreOffice (For DOCX / XLSX / PPTX)

LiteParse converts Office documents to PDF via LibreOffice.

### Ubuntu / Debian
```bash
sudo apt-get install -y libreoffice
```

### macOS
```bash
brew install libreoffice
```

### Windows
Download from https://www.libreoffice.org/download/download-libreoffice/

### Docker
```dockerfile
FROM node:20-slim
RUN apt-get update && apt-get install -y libreoffice imagemagick
RUN npm i -g @llamaindex/liteparse
```

Verify:
```bash
libreoffice --version
lit parse test.docx   # should produce text output
```

---

## ImageMagick (For PNG / JPG / TIFF images)

LiteParse uses ImageMagick to convert images to PDF before parsing.

### Ubuntu / Debian
```bash
sudo apt-get install -y imagemagick
```

### macOS
```bash
brew install imagemagick
```

### Verify
```bash
convert --version
lit parse image.png
```

---

## Python Wrapper

```bash
# Requires Node.js + LiteParse CLI to already be installed
pip install liteparse

# Test
python -c "from liteparse import LiteParse; print('OK')"
```

The Python library is a subprocess wrapper around the CLI — it is NOT a standalone parser. Node.js must be present on the system.

---

## OCR Backends

### Built-in (Tesseract.js)
No extra setup — auto-invoked for scanned pages. Parallelizes across CPU cores.

```bash
lit parse scanned.pdf   # OCR kicks in automatically
```

### PaddleOCR (Higher Accuracy)

```bash
# Start PaddleOCR server (see LiteParse GitHub)
git clone https://github.com/run-llama/liteparse
cd liteparse/ocr/paddleocr
pip install -r requirements.txt
python server.py  # starts on :8000

# Use with LiteParse
lit parse scanned.pdf --ocr-server http://localhost:8000/ocr
```

### EasyOCR

```bash
cd liteparse/ocr/easyocr
pip install -r requirements.txt
python server.py  # starts on :8001

lit parse scanned.pdf --ocr-server http://localhost:8001/ocr
```

---

## Minimal Docker Image (Gemini Agent)

```dockerfile
FROM node:20-slim

# System deps
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
      libreoffice \
      imagemagick \
      python3 \
      python3-pip && \
    rm -rf /var/lib/apt/lists/*

# LiteParse CLI
RUN npm i -g @llamaindex/liteparse

# Python deps
COPY requirements.txt .
RUN pip3 install --no-cache-dir -r requirements.txt

WORKDIR /app
COPY . .

CMD ["python3", "agent.py"]
```

`requirements.txt`:
```
google-generativeai
liteparse
pillow
```
