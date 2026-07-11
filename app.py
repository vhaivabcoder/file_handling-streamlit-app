"""
FileForge — A Streamlit UI for File Handling Operations
Create, Read, Update, and Delete text files through a clean web interface.
"""

import streamlit as st
from pathlib import Path
from datetime import datetime

# ------------------------------------------------------------------
# Page configuration
# ------------------------------------------------------------------
st.set_page_config(
    page_title="FileForge | File Handling App",
    page_icon="📁",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------
# All files created/managed by this app live in a sandboxed folder
# so the app never touches files elsewhere on the host machine.
# ------------------------------------------------------------------
STORAGE_DIR = Path("user_files")
STORAGE_DIR.mkdir(exist_ok=True)


def safe_path(filename: str) -> Path:
    """Resolve a user-supplied filename to a path inside STORAGE_DIR only."""
    filename = filename.strip()
    return STORAGE_DIR / Path(filename).name


def list_files():
    return sorted([p for p in STORAGE_DIR.iterdir() if p.is_file()])


# ------------------------------------------------------------------
# Custom styling
# ------------------------------------------------------------------
st.markdown(
    """
    <style>
        .main {
            background-color: #0e1117;
        }
        .block-container {
            padding-top: 2rem;
            max-width: 1100px;
        }
        .app-title {
            font-size: 2.6rem;
            font-weight: 800;
            background: linear-gradient(90deg, #6EE7F9, #A78BFA);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0;
        }
        .app-subtitle {
            color: #9CA3AF;
            font-size: 1.05rem;
            margin-top: 0.2rem;
            margin-bottom: 1.5rem;
        }
        .card {
            background-color: #161b22;
            border: 1px solid #262b33;
            border-radius: 14px;
            padding: 1.5rem 1.7rem;
            margin-bottom: 1.2rem;
        }
        .stButton>button {
            border-radius: 8px;
            font-weight: 600;
            padding: 0.5rem 1.2rem;
            border: none;
        }
        .stButton>button[kind="primary"] {
            background: linear-gradient(90deg, #6EE7F9, #A78BFA);
            color: #0e1117;
        }
        section[data-testid="stSidebar"] {
            background-color: #10141a;
        }
        .file-pill {
            display: inline-block;
            background-color: #1f2937;
            color: #E5E7EB;
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.85rem;
            margin: 3px 4px 3px 0;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# Header
# ------------------------------------------------------------------
st.markdown('<div class="app-title">📁 FileForge</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="app-subtitle">A simple, clean UI for Create · Read · Update · Delete file operations — built with Python & Streamlit</div>',
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# Sidebar navigation
# ------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚙️ Navigation")
    action = st.radio(
        "Choose an operation",
        ["🆕 Create File", "📖 Read File", "✏️ Update File", "🗑️ Delete File", "🗂️ File Manager"],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.markdown("### 📊 Storage stats")
    files = list_files()
    st.metric("Total files", len(files))
    total_size = sum(f.stat().st_size for f in files)
    st.metric("Total size", f"{total_size} bytes")
    st.markdown("---")
    st.caption("All files are stored safely inside a local `user_files/` folder.")

# ------------------------------------------------------------------
# CREATE
# ------------------------------------------------------------------
if action == "🆕 Create File":
    st.markdown("## 🆕 Create a New File")
    with st.container():
        st.markdown('<div class="card">', unsafe_allow_html=True)
        filename = st.text_input("File name", placeholder="e.g. notes.txt")
        content = st.text_area("File content", placeholder="Write something...", height=180)

        if st.button("Create File", type="primary"):
            if not filename.strip():
                st.warning("Please enter a file name.")
            else:
                path = safe_path(filename)
                if path.exists():
                    st.error(f"❌ A file named **{path.name}** already exists.")
                else:
                    path.write_text(content)
                    st.success(f"✅ File **{path.name}** created successfully!")
                    st.balloons()
        st.markdown("</div>", unsafe_allow_html=True)

# ------------------------------------------------------------------
# READ
# ------------------------------------------------------------------
elif action == "📖 Read File":
    st.markdown("## 📖 Read a File")
    st.markdown('<div class="card">', unsafe_allow_html=True)

    files = list_files()
    if not files:
        st.info("No files found yet. Create one first!")
    else:
        chosen = st.selectbox("Select a file", [f.name for f in files])
        if st.button("Read File", type="primary"):
            path = safe_path(chosen)
            try:
                content = path.read_text()
                st.success(f"📄 Contents of **{chosen}**")
                st.code(content or "(this file is empty)", language=None)
            except Exception as err:
                st.error(f"An error occurred: {err}")
    st.markdown("</div>", unsafe_allow_html=True)

# ------------------------------------------------------------------
# UPDATE
# ------------------------------------------------------------------
elif action == "✏️ Update File":
    st.markdown("## ✏️ Update a File")
    st.markdown('<div class="card">', unsafe_allow_html=True)

    files = list_files()
    if not files:
        st.info("No files found yet. Create one first!")
    else:
        chosen = st.selectbox("Select a file", [f.name for f in files])
        path = safe_path(chosen)

        operation = st.radio(
            "What would you like to do?",
            ["Rename", "Append content", "Overwrite content"],
            horizontal=True,
        )

        if operation == "Rename":
            new_name = st.text_input("New file name")
            if st.button("Rename", type="primary"):
                if not new_name.strip():
                    st.warning("Please enter a new file name.")
                else:
                    new_path = safe_path(new_name)
                    if new_path.exists():
                        st.error("❌ A file with that name already exists.")
                    else:
                        path.rename(new_path)
                        st.success(f"✅ Renamed to **{new_path.name}**")

        elif operation == "Append content":
            extra = st.text_area("Content to append", height=150)
            if st.button("Append", type="primary"):
                with open(path, "a") as fs:
                    fs.write("\n" + extra)
                st.success("✅ Content appended successfully!")

        elif operation == "Overwrite content":
            new_content = st.text_area("New content (replaces the file)", height=180)
            if st.button("Overwrite", type="primary"):
                path.write_text(new_content)
                st.success("✅ File overwritten successfully!")

    st.markdown("</div>", unsafe_allow_html=True)

# ------------------------------------------------------------------
# DELETE
# ------------------------------------------------------------------
elif action == "🗑️ Delete File":
    st.markdown("## 🗑️ Delete a File")
    st.markdown('<div class="card">', unsafe_allow_html=True)

    files = list_files()
    if not files:
        st.info("No files found yet. Create one first!")
    else:
        chosen = st.selectbox("Select a file to delete", [f.name for f in files])
        confirm = st.checkbox(f"I confirm I want to permanently delete '{chosen}'")
        if st.button("Delete File", type="primary", disabled=not confirm):
            path = safe_path(chosen)
            path.unlink()
            st.success(f"🗑️ **{chosen}** deleted successfully.")
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

# ------------------------------------------------------------------
# FILE MANAGER (overview / download)
# ------------------------------------------------------------------
elif action == "🗂️ File Manager":
    st.markdown("## 🗂️ File Manager")
    st.markdown('<div class="card">', unsafe_allow_html=True)

    files = list_files()
    if not files:
        st.info("No files yet. Head over to **Create File** to add one.")
    else:
        for f in files:
            stat = f.stat()
            modified = datetime.fromtimestamp(stat.st_mtime).strftime("%d %b %Y, %I:%M %p")
            col1, col2, col3 = st.columns([4, 2, 2])
            with col1:
                st.markdown(f"**📄 {f.name}**")
                st.caption(f"Last modified: {modified}  •  {stat.st_size} bytes")
            with col2:
                st.download_button(
                    "⬇️ Download",
                    data=f.read_bytes(),
                    file_name=f.name,
                    key=f"dl_{f.name}",
                )
            with col3:
                if st.button("🗑️ Delete", key=f"del_{f.name}"):
                    f.unlink()
                    st.rerun()
            st.markdown("---")

    st.markdown("</div>", unsafe_allow_html=True)

# ------------------------------------------------------------------
# Footer
# ------------------------------------------------------------------
st.markdown(
    "<div style='text-align:center; color:#6B7280; padding-top:2rem;'>"
    "Built with ❤️ using Python & Streamlit"
    "</div>",
    unsafe_allow_html=True,
)
