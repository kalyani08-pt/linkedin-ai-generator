import streamlit as st
from backend import generate_linkedin_post, GenerationError
from database_manager import init_db, save_post, fetch_post_history

# Page configuration
st.set_page_config(
    page_title="AI LinkedIn Post Generator",
    page_icon="🚀",
    layout="centered"
)

# Initialize database on startup
init_db()

st.title("🚀 AI-Powered LinkedIn Post Generator")
st.markdown("Automate high-impact professional content for your network using Python and Gemini.")

# Navigation tabs
tab1, tab2 = st.tabs(["✨ Generate Post", "📜 Post History"])

with tab1:
    st.subheader("Configure Your Post Parameters")
    
    with st.form("post_form"):
        topic_input = st.text_area("What is the main topic or idea?", placeholder="e.g., The importance of containerization in DevOps workflows...")
        
        col1, col2 = st.columns(2)
        with col1:
            tone_option = st.selectbox(
                "Select Tone", 
                ["Authoritative & Professional", "Casual & Engaging", "Inspirational", "Technical & Detailed", "Humorous"]
            )
        with col2:
            industry_option = st.selectbox(
                "Target Industry", 
                ["Tech & Software Engineering", "AI & Data Science", "Finance & Startups", "General Business", "Marketing"]
            )
            
        submitted = st.form_submit_button("Generate LinkedIn Post")
        
    if submitted:
        if not topic_input.strip():
            st.warning("Please enter a valid topic before generating!")
        else:
            with st.spinner("AI is crafting your post..."):
                try:
                    generated_content = generate_linkedin_post(topic_input, tone_option, industry_option)
                except GenerationError as exc:
                    st.error(str(exc))
                else:
                    save_post(topic_input, tone_option, industry_option, generated_content)
                    st.success("Post generated and saved successfully!")
                    st.subheader("📝 Live Preview")
                    st.markdown(generated_content)
                    st.info("Tip: Copy the text above or check your history tab!")

with tab2:
    st.subheader("Your Generated Post History")
    history = fetch_post_history()
    
    if not history:
        st.info("No past posts found yet. Try generating one!")
    else:
        for idx, (topic, tone, industry, content, timestamp) in enumerate(history):
            with st.expander(f"[{timestamp}] Topic: {topic[:40]}..."):
                st.markdown(f"**Tone:** {tone} | **Industry:** {industry}")
                st.markdown("---")
                st.markdown(content)