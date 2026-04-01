import os
import shutil
import tempfile

from faster_whisper import WhisperModel, download_model
import streamlit as st
import torch

st.set_page_config(
    page_title="Transcription App",
    page_icon="🎤",
    layout="wide",
)

st.markdown(
    """
    <style>
    div[data-testid="stButton"] > button {
        min-height: 44px;
    }
    div[data-testid="stFileUploader"] section {
        min-height: 120px;
    }
    div[data-testid="stFileUploaderDropzone"] {
        padding-top: 18px;
        padding-bottom: 18px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

BASE_DIR = os.getcwd()
MODEL_ROOT = os.path.join(BASE_DIR, "models")
FASTER_WHISPER_MODEL_DIR = os.path.join(MODEL_ROOT, "faster-whisper")
MODEL_LABEL = "Faster Whisper"
MODEL_NAMES = (
    "tiny", "tiny.en",
    "base", "base.en",
    "small", "small.en",
    "medium", "medium.en",
    "large-v1", "large-v2", "large-v3", "turbo",
)

def infer_mime_from_filename(filename: str) -> str:
    ext = os.path.splitext(filename or "")[1].lower()
    if ext in (".m4a", ".mp4", ".aac", ".mov"):
        return "audio/mp4"
    if ext == ".mp3":
        return "audio/mp3"
    if ext == ".wav":
        return "audio/wav"
    if ext in (".ogg", ".oga"):
        return "audio/ogg"
    return "audio/mpeg"


def format_timestamp(seconds):
    minutes = int(seconds // 60)
    seconds = int(seconds % 60)
    return f"{minutes:02d}:{seconds:02d}"


def transcribe_audio(model, file_name, file_bytes: bytes):
    """使用 faster-whisper 轉錄音訊或影片中的音軌。"""
    temp_path = None
    try:
        original_ext = os.path.splitext(file_name or "")[1].lower() or ".mp3"
        with tempfile.NamedTemporaryFile(delete=False, suffix=original_ext) as temp_file:
            temp_file.write(file_bytes)
            temp_path = temp_file.name

        segments, info = model.transcribe(temp_path, beam_size=5)
        segments = list(segments)
        return {
            "segments": segments,
            "duration": info.duration,
            "language": info.language,
        }
    except Exception as e:
        st.error(f"轉錄失敗：{str(e)}")
        return None
    finally:
        if temp_path and os.path.exists(temp_path):
            try:
                os.unlink(temp_path)
            except OSError:
                pass


@st.cache_resource(show_spinner=True)
def load_model(model_name: str, device: str):
    model_path = get_model_storage_dir(model_name)
    if not is_model_downloaded(model_name):
        raise RuntimeError(f"模型 `{model_name}` 尚未下載。")
    compute_type = "float16" if device == "cuda" else "int8"
    return WhisperModel(model_path, device=device, compute_type=compute_type)


def format_transcription_output(result):
    if not result or "segments" not in result:
        return "沒有可顯示的轉錄結果。"

    formatted_text = ""
    for segment in result["segments"]:
        start_time = segment.start
        text = segment.text.strip()
        if text:
            formatted_text += f"[{format_timestamp(start_time)}]\n{text}\n\n"
    return formatted_text


def init_model_state():
    default_model = "base"
    if "active_model_name" not in st.session_state:
        st.session_state.active_model_name = default_model
    if "pending_model_name" not in st.session_state:
        st.session_state.pending_model_name = st.session_state.active_model_name


def build_model_catalog():
    return [
        {
            "key": model_name,
            "model_name": model_name,
            "label": f"{MODEL_LABEL} / {model_name}",
        }
        for model_name in MODEL_NAMES
    ]


def get_model_storage_dir(model_name: str) -> str:
    return os.path.join(FASTER_WHISPER_MODEL_DIR, model_name)


def is_model_downloaded(model_name: str) -> bool:
    model_dir = get_model_storage_dir(model_name)
    required_files = ("config.json", "model.bin", "tokenizer.json", "vocabulary.txt")
    return os.path.isdir(model_dir) and all(
        os.path.exists(os.path.join(model_dir, filename)) for filename in required_files
    )


def download_model_with_progress(model_name: str):
    target_dir = get_model_storage_dir(model_name)
    os.makedirs(FASTER_WHISPER_MODEL_DIR, exist_ok=True)
    progress = st.progress(0, text=f"正在下載模型 `{model_name}`...")
    try:
        progress.progress(0.1, text=f"正在準備下載模型 `{model_name}`...")
        download_model(model_name, output_dir=target_dir)
        progress.progress(0.9, text=f"正在驗證模型 `{model_name}`...")
        if not is_model_downloaded(model_name):
            raise RuntimeError("模型下載不完整，請重試。")
        progress.progress(1.0, text=f"模型 `{model_name}` 下載完成。")
    except Exception:
        if os.path.isdir(target_dir):
            shutil.rmtree(target_dir, ignore_errors=True)
        raise


def delete_model(model_name: str):
    model_path = get_model_storage_dir(model_name)
    if not os.path.isdir(model_path):
        raise RuntimeError(f"模型 `{model_name}` 尚未下載。")
    shutil.rmtree(model_path, ignore_errors=True)


def render_status_badge(status: str) -> str:
    if status == "已下載":
        bg_color = "#dcfce7"
        text_color = "#166534"
    else:
        bg_color = "#fee2e2"
        text_color = "#991b1b"
    return (
        f"<span style='display:inline-block;padding:2px 8px;border-radius:999px;"
        f"background:{bg_color};color:{text_color};font-weight:600;font-size:0.9rem;'>"
        f"{status}</span>"
    )


def main():
    init_model_state()

    st.title("🎤 Transcription App")
    st.markdown("本地語音轉錄應用，目前使用 Faster Whisper 模型。")

    device = "cuda" if torch.cuda.is_available() else "cpu"
    device_label = "CUDA (GPU)" if device == "cuda" else "CPU"

    model_catalog = build_model_catalog()
    catalog_keys = [item["key"] for item in model_catalog]
    active_selection_key = st.session_state.pending_model_name
    selected_key = st.selectbox(
        "選擇模型",
        catalog_keys,
        index=catalog_keys.index(active_selection_key),
        format_func=lambda key: next(item["label"] for item in model_catalog if item["key"] == key),
    )
    selected_item = next(item for item in model_catalog if item["key"] == selected_key)
    st.session_state.pending_model_name = selected_item["model_name"]

    active_model = st.session_state.active_model_name
    pending_model = st.session_state.pending_model_name
    has_pending_change = pending_model != active_model
    pending_downloaded = is_model_downloaded(pending_model)
    active_downloaded = is_model_downloaded(active_model)
    current_status = "已下載" if active_downloaded else "未下載"
    pending_status = "已下載" if pending_downloaded else "未下載"
    can_delete_pending_model = pending_downloaded and pending_model != active_model

    st.subheader("1. 選擇模型")
    st.caption("先選模型，再按確認套用；只有套用後才會影響轉錄。")
    if has_pending_change:
        st.markdown(
            (
                "<div style='padding:14px 16px;border-radius:12px;background:#fff7ed;"
                "border:1px solid #fed7aa;margin:8px 0 14px 0;'>"
                f"<div style='margin-bottom:10px;'><strong>目前</strong>："
                f"{MODEL_LABEL} / {active_model} "
                f"{render_status_badge(current_status)}</div>"
                f"<div><strong>待切換</strong>：{MODEL_LABEL} / {pending_model} "
                f"{render_status_badge(pending_status)}</div>"
                "</div>"
            ),
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            (
                "<div style='padding:14px 16px;border-radius:12px;background:#eff6ff;"
                "border:1px solid #bfdbfe;margin:8px 0 14px 0;'>"
                f"<strong>目前模型</strong>：{MODEL_LABEL} / {active_model} "
                f"{render_status_badge(current_status)}"
                "</div>"
            ),
            unsafe_allow_html=True,
        )

    action_col1, action_col2, action_col3 = st.columns([1, 1, 1])
    with action_col1:
        if has_pending_change and pending_downloaded:
            if st.button(
                "確認切換模型",
                type="primary",
                use_container_width=True,
            ):
                st.session_state.active_model_name = pending_model
                st.cache_resource.clear()
                st.rerun()
        elif has_pending_change and not pending_downloaded:
            if st.button(
                "下載並切換模型",
                type="primary",
                use_container_width=True,
            ):
                try:
                    download_model_with_progress(pending_model)
                    st.session_state.active_model_name = pending_model
                    st.cache_resource.clear()
                    st.rerun()
                except Exception as e:
                    st.error(f"模型下載失敗：{str(e)}")
        elif not pending_downloaded:
            if st.button(
                "下載目前模型",
                type="primary",
                use_container_width=True,
            ):
                try:
                    download_model_with_progress(pending_model)
                    st.cache_resource.clear()
                    st.rerun()
                except Exception as e:
                    st.error(f"模型下載失敗：{str(e)}")
        else:
            st.button(
                "確認切換模型",
                type="primary",
                use_container_width=True,
                disabled=True,
            )
    with action_col2:
        if st.button("重新載入目前模型", use_container_width=True):
            st.cache_resource.clear()
            st.rerun()
    with action_col3:
        if st.button(
            "刪除選中模型",
            use_container_width=True,
            disabled=not can_delete_pending_model,
        ):
            try:
                delete_model(pending_model)
                st.cache_resource.clear()
                st.rerun()
            except Exception as e:
                st.error(f"刪除模型失敗：{str(e)}")

    if has_pending_change and not pending_downloaded:
        st.caption("狀態：這個模型尚未下載，切換時會先下載。")
    elif has_pending_change:
        st.caption("狀態：這個模型已下載，可直接切換。")
    elif pending_downloaded:
        st.caption("狀態：這個模型已下載。若要刪除，請先切換到其他模型。")
    else:
        st.caption("狀態：這個模型尚未下載，請先按「下載目前模型」。")

    st.markdown("---")
    st.subheader("2. 上傳音訊或影片檔")
    st.caption("請先選擇要轉錄的音訊或影片檔。")
    uploaded_file = st.file_uploader(
        "選擇音訊或影片檔",
        type=["mp3", "m4a", "mp4", "mov"],
        help="請上傳 MP3、M4A、MP4 或 MOV 檔案。",
        label_visibility="collapsed",
    )

    model = None
    can_transcribe = True
    try:
        model = load_model(active_model, device)
    except Exception as e:
        st.error(f"模型載入失敗：{str(e)}")
        can_transcribe = False

    st.subheader("3. 開始轉錄")

    if not can_transcribe:
        if pending_downloaded:
            st.error("目前模型無法使用，請先重新載入目前模型。")
        else:
            st.info("目前模型尚未下載，請先按「下載目前模型」。")
    elif has_pending_change:
        if pending_downloaded:
            st.info("請先按「確認切換模型」，再開始轉錄。")
        else:
            st.info("請先按「下載並切換模型」，完成後才能開始轉錄。")
    elif uploaded_file is None:
        st.caption("上傳檔案後即可開始轉錄。")
    else:
        st.success("已可開始轉錄。")

    start_transcription = st.button(
        "開始轉錄",
        type="primary",
        use_container_width=True,
        disabled=(not can_transcribe or has_pending_change),
    )

    if uploaded_file is not None:
        file_bytes = uploaded_file.getvalue()
        mime = infer_mime_from_filename(uploaded_file.name)
        st.audio(file_bytes, format=mime)

        file_size = len(file_bytes) / 1024 / 1024
        st.info(f"檔名：{uploaded_file.name} | 大小：{file_size:.2f} MB")

        if start_transcription and can_transcribe:
            with st.spinner(f"使用 {MODEL_LABEL} 轉錄中，請稍候..."):
                result = transcribe_audio(model, uploaded_file.name, file_bytes)
                if result:
                    formatted_output = format_transcription_output(result)
                    st.success("轉錄完成。")

                    col1, col2 = st.columns([2, 1])
                    with col1:
                        st.subheader("轉錄內容")
                        st.text_area("文字", formatted_output, height=400, key="transcription_output")
                    with col2:
                        st.subheader("統計資訊")
                        total_duration = result.get("duration", 0)
                        segment_count = len(result.get("segments", []))
                        st.metric("時長", f"{total_duration:.2f}s")
                        st.metric("段落數", segment_count)
                        st.metric("語言", result.get("language", "未知"))
                        st.download_button(
                            label="下載轉錄結果",
                            data=formatted_output,
                            file_name=f"{uploaded_file.name.rsplit('.', 1)[0]}_transcription.txt",
                            mime="text/plain",
                            key="download_transcription",
                        )
    elif start_transcription:
        st.warning("請先上傳音訊或影片檔，再開始轉錄。")

    st.markdown("---")
    with st.expander("進階資訊"):
        st.write(
            {
                "運行裝置": device_label,
                "模型路徑": FASTER_WHISPER_MODEL_DIR,
                "cuda_available": torch.cuda.is_available(),
                "torch_cuda": torch.version.cuda,
                "gpu_count": torch.cuda.device_count(),
                "active_model": active_model,
            }
        )

    with st.expander("使用說明"):
        st.markdown(
            """
        ### 操作步驟
        1. 在主畫面上方選擇模型
        2. 如有變更，按下「確認切換模型」
        3. 上傳音訊或影片檔
        4. 點擊「開始轉錄」
        5. 查看並下載結果

        ### 專案方向
        - 目前使用 `Faster Whisper`
        - 支援模型下載、切換與刪除
        - 轉錄結果可直接預覽與下載

        ### 注意事項
        - 支援 MP3、M4A、MP4、MOV 格式
        - 模型會下載到專案內的 `models/faster-whisper`
        - 首次載入某個模型時可能需要先下載模型檔
        - 檔案越大、模型越大，處理時間越長
        """
        )


if __name__ == "__main__":
    main()
