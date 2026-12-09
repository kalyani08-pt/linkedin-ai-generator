import streamlit as st
from content_analyzer import analyze_content, validate_content
from backend import generate_linkedin_post, GenerationError, refine_post
from refinement import OPERATIONS
from semantic_compare import semantic_similarity, numeric_changes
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

def show_analytics(content, preferences=None):
    metrics = analyze_content(content)
    st.subheader("Content Analytics")
    cols = st.columns(3)
    values = [
        ("Words", metrics["words"]), ("Sentences (approx.)", metrics["sentences"]),
        ("Characters", metrics["characters"]), ("Reading ease", metrics["readability"] if metrics["readability"] is not None else "N/A"),
        ("Hashtags", len(metrics["hashtags"])), ("Vocabulary diversity", f"{metrics['diversity']}%")
    ]
    for i, (label, value) in enumerate(values):
        cols[i % 3].metric(label, value)
    st.caption("Word count excludes hashtags and URLs. Reading ease and vocabulary diversity are descriptive, not quality scores.")
    sentiment = metrics["sentiment"]
    st.markdown(f"**Sentiment:** {metrics['sentiment_label']} (compound: {sentiment['compound']:+.2f})")
    for label, key in [("Positive", "pos"), ("Neutral", "neu"), ("Negative", "neg")]:
        st.progress(float(sentiment[key]), text=f"{label}: {sentiment[key]:.0%}")
    st.markdown("**Frequent keywords:** " + (", ".join(f"{word} ({count})" for word, count in metrics["keywords"]) or "None"))
    st.markdown("**Hashtags:** " + (" ".join(metrics["hashtags"]) or "None"))
    st.caption(f"Emoji count: {metrics['emoji_count']}. VADER sentiment is an English-language estimate.")
    if preferences:
        st.markdown("**Content validation**")
        for label, passed in validate_content(metrics, **preferences).items():
            (st.success if passed else st.warning)(label if passed else f"Not met: {label}")
    st.caption("Metrics cannot verify factual accuracy or predict LinkedIn engagement.")

# Navigation tabs
tab1, tab2, tab3 = st.tabs(["✨ Generate Post", "📜 Post History", "✍ Refine Post"])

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
            
        st.subheader("Customize your post")
        category = st.selectbox("Post category", ["General", "Internship", "Achievement", "Project showcase", "Educational", "Announcement", "Career update"])
        audience = st.selectbox("Target audience", ["Professionals", "Recruiters", "Students", "Researchers", "Industry peers", "General network"])
        left, right = st.columns(2)
        with left:
            length = st.selectbox("Post length", ["Short", "Medium", "Long"], index=1)
            style = st.selectbox("Writing style", ["Professional", "Storytelling", "Informative", "Conversational"])
        with right:
            emojis = st.selectbox("Emoji usage", ["None", "Minimal", "Moderate"], index=1)
            hashtag_count = st.slider("Number of hashtags", 0, 5, 3)
        call_to_action = st.checkbox("Include a call to action")
        facts = st.text_area("Additional verified details (optional)", placeholder="Actual responsibilities, skills or achievements to include.", max_chars=3000)
        st.caption("Only include details you can verify. AI-generated posts should be reviewed before publishing.")
        submitted = st.form_submit_button("Generate LinkedIn Post")
        
    if submitted:
        if not topic_input.strip():
            st.warning("Please enter a valid topic before generating!")
        else:
            with st.spinner("AI is crafting your post..."):
                try:
                    generated_content = generate_linkedin_post(topic_input, tone_option, industry_option,
                        category=category, audience=audience, length=length, style=style,
                        emojis=emojis, hashtag_count=hashtag_count, call_to_action=call_to_action, facts=facts)
                except GenerationError as exc:
                    st.error(str(exc))
                else:
                    save_post(topic_input, tone_option, industry_option, generated_content)
                    st.success("Post generated and saved successfully!")
                    st.session_state["latest_post"] = generated_content
                    st.session_state["latest_preferences"] = {"length": length, "hashtag_count": hashtag_count, "emojis": emojis}

    if "latest_post" in st.session_state:
        st.subheader("📝 Live Preview")
        st.markdown(st.session_state["latest_post"])
        show_analytics(st.session_state["latest_post"], st.session_state["latest_preferences"])
        st.info("Review the post before publishing.")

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

with tab3:
    st.subheader("AI Content Refinement")
    if st.button("Load latest generated post", disabled=not bool(st.session_state.get("latest_post"))):
        st.session_state["refine_draft"] = st.session_state["latest_post"]
    draft = st.text_area("Original draft (editable)", key="refine_draft", max_chars=12000, height=180)
    operation = st.selectbox("Refinement method", list(OPERATIONS))
    if st.button("Refine content"):
        if not draft.strip():
            st.warning("Enter or load a draft first.")
        else:
            with st.spinner("Refining your draft..."):
                try:
                    versions = refine_post(draft, operation)
                except GenerationError as exc:
                    st.error(str(exc))
                else:
                    st.session_state["refined_versions"] = versions
                    st.session_state["refinement_source"] = draft
                    st.session_state["refinement_revision"] = st.session_state.get("refinement_revision", 0) + 1
    versions = st.session_state.get("refined_versions", [])
    if versions:
        source = st.session_state["refinement_source"]
        st.caption("Original used for this comparison")
        st.text(source)
        index = st.selectbox("Select version", range(len(versions)), format_func=lambda i: f"Version {i+1}")
        revision = st.session_state["refinement_revision"]
        edited = st.text_area("Refined draft (editable)", value=versions[index], key=f"refined_{revision}_{index}", height=220)
        if edited.strip():
            before, after = analyze_content(source), analyze_content(edited)
            st.table([{"Metric": label, "Original": str(before[key]), "Refined": str(after[key])}
                      for label, key in [("Words", "words"), ("Reading ease", "readability"), ("Vocabulary diversity (%)", "diversity"), ("Sentiment", "sentiment_label")]])
            removed, added = numeric_changes(source, edited)
            if removed or added:
                st.warning(f"Numeric tokens changed. Removed: {removed or 'None'}; added: {added or 'None'}. Review manually.")
            if st.button("Calculate semantic similarity"):
                with st.spinner("Loading local embedding model and comparing text..."):
                    try:
                        score = semantic_similarity(source, edited)
                    except Exception:
                        st.error("Embedding model unavailable. Check your connection and installation.")
                    else:
                        st.metric("Cosine similarity (-1 to 1)", f"{score:.3f}")
            st.caption("Similarity and numeric checks cannot establish factual accuracy. Review all drafts before publishing.")
            st.download_button("Download refined draft", edited, file_name="linkedin-post.txt", mime="text/plain")
