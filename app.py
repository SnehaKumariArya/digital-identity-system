import streamlit as st
import json
import requests

st.set_page_config(page_title="Digital Identity Dashboard", page_icon="🎓", layout="wide")

BACKEND_URL = "http://127.0.0.1:8000"

st.title("🎓 Student AI Digital Identity System")
st.caption("Transforming scattered academic fragments into an intelligent, searchable knowledge graph for automated portfolios.")
st.markdown("---")

def fetch_local_graph():
    try:
        response = requests.get(f"{BACKEND_URL}/graph-data").json()
        nodes = response.get("nodes", [])
        edges = response.get("edges", [])
        
        formatted_nodes = []
        for n in nodes:
            formatted_nodes.append((n[1], n[2], n[3], n[4], n[5], n[6]))
            
        formatted_edges = []
        for e in edges:
            formatted_edges.append((e[1], e[2], e[3]))
            
        return formatted_nodes, formatted_edges
    except Exception:
        return [], []

with st.sidebar:
    st.header("📥 Data Ingestion Engine")
    st.write("Upload certificates, project reports, or letters. The AI will instantly parse them and build your portfolio.")
    
    uploaded_file = st.file_uploader("Choose a student PDF document", type=["pdf"])
    
    if uploaded_file is not None:
        if st.button("🚀 Process with AI Core"):
            with st.spinner("AI is parsing layers and extracting graph edges..."):
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                    response = requests.post(f"{BACKEND_URL}/upload", files=files)
                    
                    if response.status_code == 200:
                        st.success(f"Successfully processed {uploaded_file.name}!")
                        st.balloons()
                    else:
                        st.error("Backend error occurred processing file.")
                except Exception as e:
                    st.error(f"Could not connect to FastAPI server: {e}")

nodes, edges = fetch_local_graph()

tab1, tab2, tab3 = st.tabs(["🕒 Journey Timeline", "🔍 Smart Discovery Engine", "🕸️ Relationship Network"])

with tab1:
    st.subheader("Your Academic & Professional Evolution")
    
    if not nodes:
        st.info("Your timeline is currently empty. Drop a PDF file in the sidebar tool to populate nodes!")
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Extracted Milestones", len(nodes))
        c2.metric("Connected Graph Edges", len(edges))
        
        all_skills = set()
        for n in nodes:
            try:
                all_skills.update(json.loads(n[5]))
            except:
                pass
        c3.metric("Skills Analyzed & Verified", len(all_skills))
        st.markdown("<br>", unsafe_url_escape=True)
        
        for node in nodes:
            category, title, org, date, summary, skills_json = node
            try:
                skills = json.loads(skills_json)
            except:
                skills = []
            
            with st.container(border=True):
                col1, col2 = st.columns([1, 4])
                with col1:
                    st.markdown(f"### `📅 {date}`")
                    st.markdown(f"**Tag:** `{category}`")
                with col2:
                    st.markdown(f"### {title}")
                    st.markdown(f"**Authority/Context:** *{org}*")
                    st.write(summary)
                    
                    skill_badges = " ".join([f"`{s}`" for s in skills])
                    st.markdown(f"**Skills Unlocked:** {skill_badges}")

with tab2:
    st.subheader("Instant Semantic Retrieval")
    search_query = st.text_input("💬 Type any skill or concept to locate original items (e.g. 'Python', 'FastAPI')")
    
    if search_query:
        try:
            res = requests.get(f"{BACKEND_URL}/search", params={"query": search_query}).json()
            matches = res.get("results", [])
            
            st.metric(label="Total Matches Found", value=len(matches))
            
            for item in matches:
                with st.expander(f"📁 [{item['category']}] {item['title']}"):
                    st.markdown(f"**Organization:** {item['organization']} | **Timeline:** {item['date_marker']}")
                    st.write(item['summary'])
                    st.markdown(f"**Keywords:** {', '.join(item['skills'])}")
        except Exception as e:
            st.error(f"Search query connection break: {e}")
    else:
        st.write("Enter a keyword above to scan the graph database indexes.")

with tab3:
    st.subheader("Interconnected Identity Graph Connections")
    if not edges:
        st.info("No explicit relationship links generated yet.")
    else:
        st.write("The AI layer automatically drew these structural connections from your portfolio files:")
        for edge in edges:
            src, tgt, rel_type = edge
            st.markdown(f"🔹 **{src}** ─── `[{rel_type}]` ───> **{tgt}**")