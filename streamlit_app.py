import streamlit as st
from pathlib import Path
from app import make_graph
from pyvis.network import Network

st.set_page_config(page_title="Notesverse", page_icon="📝", layout="wide")
st.title("📝Notesverse")



# ── Session state ─────────────────────────────────────────────────────────────
if "selected_file" not in st.session_state:
    st.session_state.selected_file = None
if "expanded_dirs" not in st.session_state:
    st.session_state.expanded_dirs = set()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("📁 Explorer")
    root = Path("./notes").resolve()

    if not root.exists() or not root.is_dir():
        st.error("Directory not found.")
        st.stop()

    # ── Recursive tree renderer ───────────────────────────────────────────────
    def render_tree(path: Path, depth: int = 0):
        try:
            entries = sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
        except PermissionError:
            return

        for entry in entries:
            if entry.name.startswith(".") and entry.name not in {".env"}:
                continue
            if entry.is_dir():
                key = str(entry)
                pad = "\u00a0" * (depth * 4)
                is_open = key in st.session_state.expanded_dirs
                arrow = "▼" if is_open else "▶"
                if st.button(f"{pad}{arrow} 📂 {entry.name}", key=f"dir_{key}",
                             use_container_width=True, help=str(entry)):
                    if is_open:
                        st.session_state.expanded_dirs.discard(key)
                    else:
                        st.session_state.expanded_dirs.add(key)
                    st.rerun()
                if is_open:
                    render_tree(entry, depth + 1)

            elif entry.is_file() and entry.suffix == ".ns":
                pad = "\u00a0" * (depth * 4)
                is_selected = st.session_state.selected_file == str(entry)
                btn_type = "primary" if is_selected else "secondary"
                if st.button(f"{pad}📄 {entry.name}", key=f"file_{entry}",
                             use_container_width=True, type=btn_type, help=str(entry)):
                    st.session_state.selected_file = str(entry)
                    st.rerun()

    render_tree(root)

    st.divider()

    # ── New file ──────────────────────────────────────────────────────────────
    st.subheader("➕ New file")
    all_dirs = [str(root)] + sorted(
        str(d) for d in root.rglob("*")
        if d.is_dir() and not any(
            part.startswith(".") for part in d.relative_to(root).parts
        )
    )
    create_in = st.selectbox(
        "In directory", all_dirs,
        format_func=lambda p: "All notes" if p == str(root) else str(Path(p).relative_to(root))
    )
    new_name = st.text_input("Filename", placeholder="notes")
    if st.button("Create file", use_container_width=True):
        if not new_name.strip():
            st.warning("Enter a filename first.")
        else:
            new_name = new_name + ".ns"
            new_path = Path(create_in) / new_name.strip()
            if new_path.exists():
                st.warning("File already exists.")
            else:
                new_path.write_text("")
                st.session_state.selected_file = str(new_path)
                st.session_state.expanded_dirs.add(create_in)
                st.success(f"Created {new_name}")
                st.rerun()

# ── Main: Editor ──────────────────────────────────────────────────────────────
if not st.session_state.selected_file:
    st.info("👈 Select a file from the explorer to start editing.")
    st.stop()

selected_file = Path(st.session_state.selected_file)

if not selected_file.exists():
    st.warning("File no longer exists. Please select another.")
    st.session_state.selected_file = None
    st.stop()

try:
    original_content = selected_file.read_text(encoding="utf-8")
except Exception as e:
    st.error(f"Could not read file: {e}")
    st.stop()

try:
    rel_path = selected_file.relative_to(root)
except ValueError:
    rel_path = selected_file

st.subheader(f"`{rel_path}`")


col_edit, col_preview = st.columns([1, 1], gap="large")

with col_edit:
    edited_content = st.text_area(
        "Content",
        value=original_content,
        height=520,
        label_visibility="collapsed",
        key=f"editor_{selected_file}",
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("💾 Save", use_container_width=True, type="primary"):
            selected_file.write_text(edited_content, encoding="utf-8")
            st.success("Saved!")
    with c2:
        if st.button("↩️ Revert", use_container_width=True):
            st.rerun()
    with c3:
        if st.button("🗑️ Delete", use_container_width=True):
            selected_file.unlink()
            st.session_state.selected_file = None
            st.warning(f"Deleted {selected_file.name}")
            st.rerun()

with col_preview:
    st.markdown("**Preview**")
    graph = make_graph(str(selected_file))
    graph_html = graph.generate_html()
    st.html(graph_html, unsafe_allow_javascript=True)



# ── Footer stats ──────────────────────────────────────────────────────────────
st.divider()
lines = edited_content.count("\n") + 1
words = len(edited_content.split())
chars = len(edited_content)
st.caption(f"Lines: {lines} · Words: {words} · Characters: {chars}")