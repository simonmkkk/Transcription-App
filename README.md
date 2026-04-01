# Transcription App 🎤

這是一個本地語音轉錄應用，使用 `Streamlit` 提供介面，並以 `uv` 管理 Python 環境與依賴。專案目前使用 `faster-whisper` 作為轉錄核心，不需要額外安裝系統級 `ffmpeg.exe`。

## 功能特色

- 支援 `MP3`、`M4A`、`MP4`、`MOV`
- 自動生成 `[MM:SS]` 格式時間戳
- 主畫面上方單一選單選擇模型
- 模型切換需先確認，避免誤觸下載
- 支援模型下載、切換、刪除
- 自動偵測 `CPU` / `CUDA`
- 支援音訊預覽與轉錄結果下載
- 顯示時長、段落數與偵測語言

## 技術棧

- `Python`
- `uv`
- `Streamlit`
- `faster-whisper`
- `torch`

## GPU 說明

本專案已在 `pyproject.toml` 中將 `torch` 固定到 PyTorch 的 CUDA wheel index，因此在有相容 NVIDIA 顯卡與驅動的 Windows 環境下，`uv sync` 會安裝 CUDA 版 PyTorch，而不是 CPU 版。

如果你想確認目前是否成功使用 GPU，可執行：

```bash
uv run python -c "import torch; print(torch.__version__); print(torch.cuda.is_available()); print(torch.version.cuda)"
```

若輸出類似以下內容，就代表已啟用 CUDA：

```text
2.11.0+cu128
True
12.8
```

## 環境需求

- 已安裝 `uv`
- Python `3.10+`

## 安裝與啟動

### 1. 安裝依賴

在專案根目錄執行：

```bash
uv sync
```

這會建立 `.venv` 並安裝 `pyproject.toml` 中定義的依賴。

### 2. 啟動應用

```bash
uv run streamlit run app.py
```

啟動後通常會在瀏覽器打開 `http://localhost:8501`。

### 3. Windows 快速啟動

也可以直接執行：

```bat
start.bat
```

這個腳本會：

- 切換到專案目錄
- 執行 `uv sync`
- 以 `uv run streamlit run app.py` 啟動應用

## 使用方式

1. 在主畫面上方選擇模型
2. 若模型尚未下載，按下 `下載並切換模型`
3. 若模型已下載，按下 `確認切換模型`
4. 上傳音訊或影片檔
5. 點擊 `開始轉錄`
6. 等待轉錄完成後查看、複製或下載結果

## 輸出格式

輸出內容會整理為以下格式：

```text
[12:34]
這是第一段轉錄的文字內容

[15:07]
這是第二段轉錄的文字內容
```

- 每段文字前會顯示起始時間戳
- 段落之間會保留空行，方便閱讀與後續整理

## 項目結構

```text
.
├── app.py                   # Streamlit 主程式
├── models/faster-whisper/   # Faster Whisper 模型下載與快取目錄
├── pyproject.toml    # uv 專案與依賴設定
├── start.bat         # Windows 啟動腳本
├── README.md         # 使用說明
```

## 注意事項

- 首次下載模型時需要網路連線
- 較大的模型與較長的音檔會顯著增加處理時間
- 如果使用 GPU，需確保本機 `torch` 與 CUDA 環境可正常運作
- `faster-whisper` 透過 `PyAV` 解碼音訊，不需要另外安裝系統級 `ffmpeg.exe`

## 常見問題

### `uv` 指令不存在

請先安裝 `uv`：

- 官方文件：[Astral uv](https://docs.astral.sh/uv/)

### 模型下載失敗

請確認網路連線正常，必要時再重新執行一次 `uv run streamlit run app.py`。

本專案會將模型下載到專案目錄中的：

```text
models/faster-whisper
```

### 顯卡有被系統偵測到，但程式仍顯示 CPU

這通常表示目前安裝的是 CPU 版 `torch`。本專案現在已透過 `uv` 設定固定使用 CUDA 版 PyTorch；如果你之前建立過舊環境，請重新執行：

```bash
uv sync
```

然後再用上面的檢查指令確認 `torch.cuda.is_available()` 是否為 `True`。

## 授權

本項目僅供學習與個人使用。
