import streamlit as st
import re
import os
from io import BytesIO
from zipfile import ZipFile

st.title("📁 ファイル名リネームツール")
st.caption("命名ルール：アルファベット1〜2文字 + 数字4桁 + '-' + 数字3桁（例: A33042-010）")

uploaded_files = st.file_uploader("ファイルを選択（複数可）", accept_multiple_files=True)
download_ready = False

if uploaded_files:
    renamed_files = []
    skipped_files = []
    zip_buffer = BytesIO()

    pattern = re.compile(r"^[A-Z]{1,2}\d{4}-\d{3}")

    with ZipFile(zip_buffer, "w") as zipf:
        for uploaded in uploaded_files:
            old_name = uploaded.name
            match = pattern.match(old_name)
            
            if not match:
                skipped_files.append(old_name)
                continue

            base_name = match.group(0)
            ext = os.path.splitext(old_name)[1]
            new_name = f"{base_name}{ext}"

            # 同名ファイルがあったら別名を付ける
            counter = 1
            while new_name in [f[0] for f in renamed_files]:
                new_name = f"{base_name}_{counter}{ext}"
                counter += 1

            # zipに保存
            zipf.writestr(new_name, uploaded.getbuffer())
            renamed_files.append((new_name, old_name))

    zip_buffer.seek(0)
    st.success(f"{len(renamed_files)} 件をリネームしました！")
    download_ready = True

    st.subheader("📝 リネーム結果")
    for new, old in renamed_files:
        st.write(f"✅ `{old}` → `{new}`")

    if skipped_files:
        st.subheader("⚠️ スキップされたファイル")
        for f in skipped_files:
            st.write(f"⏭️ {f}")

    if download_ready:
        st.download_button(
            "💾 ZIPをダウンロード",
            data=zip_buffer,
            file_name="renamed_files.zip",
            mime="application/zip"
        )
