import streamlit as st
import json
import os
import streamlit.components.v1 as components

st.set_page_config(layout="wide", page_title="Vision-to-HTML Audit Tool")

# --- DATA LOADING ---
@st.cache_data
def load_data(json_path):
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)

# Sidebar Configuration
st.sidebar.title("🛠️ Audit Settings")
json_file = st.sidebar.text_input("Path to Processed JSON", "processed_results.json")
img_parent_dir = st.sidebar.text_input("Parent Image Folder", r".\assets\LiveCaptured-External")

if os.path.exists(json_file):
    data = load_data(json_file)
    total_items = len(data)

    # --- NAVIGATION ---
    if 'index' not in st.session_state:
        st.session_state.index = 0

    col1, col2, col3 = st.sidebar.columns([1, 2, 1])
    if col1.button("⬅️ Prev") and st.session_state.index > 0:
        st.session_state.index -= 1
    if col3.button("Next ➡️") and st.session_state.index < total_items - 1:
        st.session_state.index += 1
    
    st.session_state.index = st.sidebar.slider("Quick Navigate", 0, total_items - 1, st.session_state.index)

    # --- DATA PARSING ---
    current_item = data[st.session_state.index]
    basename = current_item.get("image_basename")
    
    # Image Path Logic
    primary_img_path = current_item.get("image")
    fallback_img_path = os.path.join(img_parent_dir, basename) if basename else None
    final_img_path = primary_img_path if primary_img_path and os.path.exists(primary_img_path) else fallback_img_path

    # HTML Loading Logic
    html_path = current_item.get("html_page")
    
    # Load HTML content into session state so it persists during editing
    if f"html_content_{st.session_state.index}" not in st.session_state:
        if html_path and os.path.exists(html_path):
            with open(html_path, 'r', encoding='utf-8') as f:
                st.session_state[f"html_content_{st.session_state.index}"] = f.read()
        else:
            st.session_state[f"html_content_{st.session_state.index}"] = ""

    # --- UI DISPLAY ---
    st.title(f"🔍 Reviewing: {basename}")
    st.info(f"**Category:** {current_item.get('image_category')}")

    view_col_left, view_col_right = st.columns(2)

    with view_col_left:
        st.subheader("🖼️ Original Screenshot")
        if final_img_path and os.path.exists(final_img_path):
            st.image(final_img_path, use_container_width=True)
        else:
            st.error("Image file not found.")

    with view_col_right:
        # --- TOGGLE & EDITOR LOGIC ---
        st.subheader("🌐 Rendered AI HTML")
        
        # Mode Toggle
        edit_mode = st.toggle("💻 View/Edit Raw HTML", value=False)

        if edit_mode:
            # Code Editor View
            edited_html = st.text_area(
                "HTML Editor (Changes are live in preview when toggled off)",
                value=st.session_state[f"html_content_{st.session_state.index}"],
                height=700,
                key=f"editor_{st.session_state.index}"
            )
            # Sync editor back to session state
            st.session_state[f"html_content_{st.session_state.index}"] = edited_html
            
            if st.button("💾 Save Changes to File"):
                with open(html_path, "w", encoding="utf-8") as f:
                    f.write(edited_html)
                st.success("File updated successfully!")
        else:
            # Rendered Preview View
            html_to_render = st.session_state[f"html_content_{st.session_state.index}"]
            components.html(html_to_render, height=800, scrolling=True)

    # Sidebar Footer
    st.sidebar.markdown("---")
    st.sidebar.write(f"**Assignee:** {current_item.get('assignee')}")
    st.sidebar.markdown(f"**Item {st.session_state.index + 1} of {total_items}**")

else:
    st.error(f"Could not find JSON file at: {json_file}")