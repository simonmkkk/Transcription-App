# Whisper / Transcription App

[繁體中文](#繁體中文) | [English](#english)

---

## 繁體中文

### 專案簡介

這是一個本地端語音轉錄工具，使用 `Streamlit` 提供網頁介面，並以 `faster-whisper` 作為語音辨識核心。使用者可以在本機下載與管理 Whisper 模型，接著上傳音訊或影片檔，產生附帶時間戳的逐段轉錄文字。

本專案的設計重點是：

- 本地執行，降低資料外送需求
- 提供簡單易用的圖形介面
- 內建模型下載、切換與刪除流程
- 支援轉錄結果即時預覽與文字檔下載

### 主要功能

- 支援本地語音轉錄
- 支援模型管理：
  - 下載模型
  - 切換作用中的模型
  - 刪除未使用模型
- 支援音訊與影片檔上傳
- 自動顯示轉錄內容、語言、時長與段落數
- 匯出 `.txt` 轉錄結果
- 自動偵測可用裝置，優先使用 CUDA GPU，否則退回 CPU

### 目前支援的檔案格式

- `mp3`
- `m4a`
- `mp4`
- `mov`

### 目前可選模型

專案目前提供以下 `faster-whisper` 模型名稱：

- `tiny`
- `tiny.en`
- `base`
- `base.en`
- `small`
- `small.en`
- `medium`
- `medium.en`
- `large-v1`
- `large-v2`
- `large-v3`
- `turbo`

模型會下載到專案內的 `models/faster-whisper/` 目錄。

### 技術棧

- `Python 3.10+`
- `Streamlit`
- `faster-whisper`
- `PyTorch`
- `uv` 用於依賴與執行環境管理

### 專案結構

```text
.
|-- app.py               # Streamlit 主程式
|-- start.bat            # Windows 啟動腳本
|-- pyproject.toml       # 專案設定與依賴
|-- uv.lock              # 鎖定依賴版本
`-- models/              # 模型下載位置（執行後產生）
```

### 執行需求

建議環境：

- Windows 10/11
- Python 3.10 以上
- 已安裝 `uv`
- 如需 GPU 加速，需具備可用的 NVIDIA CUDA 環境

> 注意：`pyproject.toml` 目前將 `torch` 指向 `pytorch-cu128` 索引，表示專案配置偏向 CUDA 12.8 環境。若你的電腦沒有相容的 NVIDIA GPU 或 CUDA 環境，仍可能以 CPU 執行，但實際安裝與效能表現會取決於本機環境。

### 安裝方式

#### 方式一：使用 `start.bat` 直接啟動（Windows）

這是最簡單的啟動方式。

```bat
start.bat
```

這個腳本會自動：

1. 切換到專案目錄
2. 執行 `uv sync`
3. 啟動 Streamlit 應用程式

#### 方式二：手動啟動

1. 安裝 `uv`

官方文件：
[https://docs.astral.sh/uv/](https://docs.astral.sh/uv/)

1. 安裝依賴

```powershell
uv sync
```

1. 啟動應用程式

```powershell
uv run streamlit run app.py
```

啟動後，Streamlit 會在本機開啟瀏覽器頁面；若未自動開啟，可查看終端輸出的本機網址。

### 使用流程

1. 啟動應用程式
2. 在頁面上方選擇要使用的模型
3. 若模型尚未下載，按下下載按鈕
4. 若切換了模型，按下確認套用
5. 上傳音訊或影片檔
6. 點擊「開始轉錄」
7. 在頁面中查看結果，並視需要下載 `.txt` 檔

### 介面說明

#### 1. 模型管理

介面會顯示：

- 目前作用中的模型
- 待切換模型
- 模型是否已下載

並提供以下操作：

- `下載目前模型`
- `下載並切換模型`
- `確認切換模型`
- `重新載入目前模型`
- `刪除選中模型`

#### 2. 檔案上傳

使用者可上傳支援格式的音訊或影片檔。上傳後，介面會顯示：

- 音訊播放器預覽
- 檔名
- 檔案大小

#### 3. 轉錄結果

完成後會顯示：

- 附時間戳的逐段文字
- 音訊總時長
- 段落數
- 偵測語言
- 下載轉錄結果按鈕

### 輸出格式

轉錄輸出採用以下格式：

```text
[00:00]
第一段文字

[00:12]
第二段文字
```

每一段前方會附上起始時間，便於後續整理、校對或製作字幕。

### 設計特點

- 模型以快取方式載入，避免重複初始化造成額外等待
- 上傳檔案會先寫入暫存檔，再交由模型處理
- 暫存檔在處理後會自動清除
- 若模型切換尚未套用，系統會阻止直接轉錄，避免使用者誤判當前模型

### 已知限制

- 目前介面語言以中文為主
- 上傳格式目前限制為 `mp3`、`m4a`、`mp4`、`mov`
- 時間戳格式目前精度為分鐘與秒，不含毫秒
- 較大的模型與較長的媒體檔案會明顯增加處理時間與記憶體需求
- 首次下載模型可能需要較長時間

### 疑難排解

#### `uv` 無法使用

請先安裝 `uv`，並確認它已加入系統 `PATH`。

#### 模型下載失敗

請檢查：

- 網路連線是否正常
- 磁碟空間是否足夠
- 是否有權限寫入專案目錄下的 `models/`

#### 模型載入失敗

可嘗試：

- 按下「重新載入目前模型」
- 刪除有問題的模型後重新下載
- 檢查本機的 `torch` / CUDA 環境是否相容

#### 轉錄速度很慢

可能原因：

- 正在使用 CPU 而非 GPU
- 模型體積較大
- 音訊或影片檔案較長

### 後續可擴充方向

- 支援更多輸入格式
- 匯出 `srt` 或 `vtt` 字幕格式
- 增加語言選項與轉錄參數控制
- 支援批次處理
- 增加逐段複製、搜尋與編輯功能

### 授權與使用說明

目前儲存庫內尚未明確提供授權條款。若此專案將對外發布，建議補充：

- `LICENSE`
- 第三方模型與套件使用說明
- 隱私與資料處理聲明

---

## English

### Overview

This project is a local transcription tool built with `Streamlit` for the UI and `faster-whisper` for speech recognition. It allows users to download and manage Whisper models locally, upload an audio or video file, and generate timestamped transcription output in a simple browser-based interface.

The project is designed to be:

- local-first for better control over data handling
- easy to use through a lightweight web UI
- practical for model management and quick transcription workflows

### Key Features

- Local speech transcription
- Built-in model management:
  - download models
  - switch the active model
  - delete unused models
- Audio and video file upload
- Timestamped transcription output
- Result preview and `.txt` export
- Automatic device detection with CUDA preference when available

### Supported Input Formats

- `mp3`
- `m4a`
- `mp4`
- `mov`

### Available Models

The current app exposes the following `faster-whisper` model options:

- `tiny`
- `tiny.en`
- `base`
- `base.en`
- `small`
- `small.en`
- `medium`
- `medium.en`
- `large-v1`
- `large-v2`
- `large-v3`
- `turbo`

Downloaded models are stored under `models/faster-whisper/`.

### Tech Stack

- `Python 3.10+`
- `Streamlit`
- `faster-whisper`
- `PyTorch`
- `uv` for dependency and environment management

### Project Structure

```text
.
|-- app.py               # Main Streamlit application
|-- start.bat            # Windows startup script
|-- pyproject.toml       # Project metadata and dependencies
|-- uv.lock              # Locked dependency versions
`-- models/              # Downloaded models (generated at runtime)
```

### Requirements

Recommended environment:

- Windows 10/11
- Python 3.10 or later
- `uv` installed
- NVIDIA CUDA environment if you want GPU acceleration

> Note: `pyproject.toml` currently points `torch` to the `pytorch-cu128` index, which suggests the setup is intended for CUDA 12.8 environments. The app may still run on CPU depending on your machine, but installation and performance will depend on your local configuration.

### Installation

#### Option 1: Start with `start.bat`

This is the simplest way to run the project on Windows.

```bat
start.bat
```

The script will:

1. move into the project directory
2. run `uv sync`
3. launch the Streamlit app

#### Option 2: Run manually

1. Install `uv`

Official docs:
[https://docs.astral.sh/uv/](https://docs.astral.sh/uv/)

1. Install dependencies

```powershell
uv sync
```

1. Start the app

```powershell
uv run streamlit run app.py
```

Once started, Streamlit should open in your browser automatically. If not, use the local URL printed in the terminal.

### How to Use

1. Launch the application
2. Select the model you want to use
3. Download the model if it is not available yet
4. Confirm the model switch if needed
5. Upload an audio or video file
6. Click `Start Transcription`
7. Review the result and download the `.txt` output if needed

### UI Sections

#### 1. Model Management

The interface shows:

- the currently active model
- the pending model selection
- whether a model has already been downloaded

Available actions include:

- `Download current model`
- `Download and switch model`
- `Confirm model switch`
- `Reload current model`
- `Delete selected model`

#### 2. File Upload

After uploading a supported file, the app displays:

- an embedded media preview
- file name
- file size

#### 3. Transcription Result

After transcription finishes, the app shows:

- timestamped text output
- total duration
- segment count
- detected language
- a download button for the transcription file

### Output Format

The generated text is formatted like this:

```text
[00:00]
First segment

[00:12]
Second segment
```

Each block includes its start time, which makes the output easier to review, edit, or convert into subtitles later.

### Implementation Notes

- Models are cached after loading to reduce repeated initialization cost
- Uploaded files are written to a temporary file before transcription
- Temporary files are cleaned up automatically after processing
- The app prevents transcription while a model switch is still pending, reducing user confusion about which model is actually in use

### Known Limitations

- The UI is currently primarily in Chinese
- Supported upload types are currently limited to `mp3`, `m4a`, `mp4`, and `mov`
- Timestamps currently use minute-and-second precision only
- Larger models and longer media files require more time and memory
- First-time model downloads may take a while

### Troubleshooting

#### `uv` is not available

Install `uv` first and make sure it is on your system `PATH`.

#### Model download fails

Check:

- your internet connection
- available disk space
- whether the app can write to `models/`

#### Model loading fails

Try:

- clicking `Reload current model`
- deleting the problematic model and downloading it again
- checking whether your local `torch` / CUDA setup is compatible

#### Transcription is slow

Common reasons:

- the app is running on CPU instead of GPU
- a larger model is selected
- the media file is long

### Possible Future Enhancements

- support more input formats
- export subtitle formats such as `srt` and `vtt`
- expose more language and transcription parameters
- support batch processing
- add result search, inline editing, or segment-level actions

### License

No explicit license file is currently present in the repository. If you plan to distribute this project, consider adding:

- a `LICENSE` file
- usage notes for third-party models and packages
- a privacy/data-handling statement
