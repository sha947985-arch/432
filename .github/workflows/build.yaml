name: Build EXE

on:
  push:
    branches: [ main ]
  workflow_dispatch:

jobs:
  build:
    runs-on: windows-latest
    steps:
      - name: Checkout code
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install pyinstaller
          pip install requests Pillow mss numpy imageio imageio-ffmpeg pyaudiowpatch psutil pywin32 pycryptodome

      - name: Build EXE
        run: pyinstaller --onefile --noconsole --name "OneDriveSync" monitor.py

      - name: Upload EXE as artifact
        uses: actions/upload-artifact@v4
        with:
          name: build-exe
          path: dist/OneDriveSync.exe
          retention-days: 7
