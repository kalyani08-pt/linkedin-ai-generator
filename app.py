import streamlit as st
from content_analyzer import analyze_content, validate_content
from backend import generate_linkedin_post, GenerationError, refine_post
from refinement import OPERATIONS
from semantic_compare import semantic_similarity, numeric_changes
from database_manager import init_db, save_post, list_posts, edit_post, set_favorite, delete_post, library_stats
from library_export import export_csv, export_json, export_txt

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
tab1, tab2, tab3 = st.tabs(["✨ Generate Post", "📚 Content Library", "✍ Refine Post"])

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
                    save_post(topic_input, tone_option, industry_option, generated_content, category=category,
                        preferences={"audience": audience, "length": length, "style": style, "emojis": emojis,
                                     "hashtag_count": hashtag_count, "call_to_action": call_to_action})
                    st.success("Post generated and saved successfully!")
                    st.session_state["latest_post"] = generated_content
                    st.session_state["latest_preferences"] = {"length": length, "hashtag_count": hashtag_count, "emojis": emojis}

    if "latest_post" in st.session_state:
        st.subheader("📝 Live Preview")
        st.markdown(st.session_state["latest_post"])
        show_analytics(st.session_state["latest_post"], st.session_state["latest_preferences"])
        st.info("Review the post before publishing.")

with tab2:
    st.subheader("Content Library")
    stats = library_stats()
    for col, (label,key) in zip(st.columns(3), [("Saved posts","total"),("Favorites","favorites"),("Refined","refined")]):
        col.metric(label, stats[key])
    all_posts = list_posts()
    search = st.text_input("Search posts")
    categories = sorted({p["category"] for p in all_posts if p["category"]})
    tones = sorted({p["tone"] for p in all_posts if p["tone"]})
    col1, col2 = st.columns(2)
    selected_category = col1.selectbox("Filter category", [None]+categories, format_func=lambda x: x or "All")
    selected_tone = col2.selectbox("Filter tone", [None]+tones, format_func=lambda x: x or "All")
    only_favorites = st.checkbox("Favorites only")
    use_dates = st.checkbox("Filter by date")
    since = until = None
    if use_dates:
        since = st.date_input("From")
        until = st.date_input("To")
    posts = list_posts(search, selected_category, selected_tone, only_favorites, since, until)
    st.caption(f"{len(posts)} matching posts")
    for col, (label, data, filename, mime) in zip(st.columns(3), [
        ("Export TXT", export_txt(posts), "posts.txt", "text/plain"),
        ("Export CSV", export_csv(posts), "posts.csv", "text/csv"),
        ("Export JSON", export_json(posts), "posts.json", "application/json")]):
        col.download_button(label, data, filename, mime)
    for post in posts:
        pid = post["id"]
        with st.expander(f"{'★ ' if post['favorite'] else ''}{post['topic']} · {post['created_at']} · #{pid}"):
            st.caption(f"{post['category']} | {post['tone']} | {post['kind']}")
            if post["source_content"]:
                st.caption("Original source")
                st.text(post["source_content"])
            with st.form(f"edit_{pid}"):
                text = st.text_area("Saved post", value=post["content"] or "", height=180)
                if st.form_submit_button("Save edits"):
                    if text.strip():
                        edit_post(pid, text)
                        st.rerun()
                    else:
                        st.warning("Post cannot be empty.")
            if st.button("Remove favorite" if post["favorite"] else "Add favorite", key=f"fav_{pid}"):
                set_favorite(pid, not post["favorite"])
                st.rerun()
            confirmed = st.checkbox("Confirm permanent deletion", key=f"confirm_{pid}")
            if st.button("Delete post", key=f"delete_{pid}", disabled=not confirmed):
                delete_post(pid)
                st.rerun()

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
                    st.session_state["refinement_operation"] = operation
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
            if st.button("Save refined version to library"):
                save_post("Refined draft", "Refined", "General", edited, category="General",
                          kind="refined", source_content=source,
                          preferences={"operation": st.session_state["refinement_operation"]})
                st.success("Refined version saved. Original source preserved.")
            st.download_button("Download refined draft", edited, file_name="linkedin-post.txt", mime="text/plain")
