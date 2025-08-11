import streamlit as st
import requests
import json
import time
import google.generativeai as genai
from datetime import datetime, timedelta
import re
from urllib.parse import quote

# API Keys Configuration
GEMINI_API_KEY = "AIzaSyDxOT0qyfHbf162QSfOEgHtTvzgsK90H6w"
YOUTUBE_API_KEY = "AIzaSyDf3aAnAyrmGxp2imtzM1YUyCqwEtQG8mY"
GOOGLE_CUSTOM_SEARCH_API_KEY = "AIzaSyDnPnEBzfGYJrx4LNxpHk1vsvVe6BrWE4Y"
GOOGLE_CSE_ID = "AIzaSyDBv8BRhXJZb6Ne7_PdZHls4lkQApvqCL0"

# Configure Gemini
genai.configure(api_key=GEMINI_API_KEY)

# App Configuration
st.set_page_config(
    page_title="Professional Script Generator",
    page_icon="📝",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .script-container {
        background: #f8f9fa;
        padding: 2rem;
        border-radius: 10px;
        border-left: 5px solid #667eea;
        margin: 1rem 0;
    }
    .research-section {
        background: #e8f4f8;
        padding: 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    .progress-info {
        background: #fff3cd;
        padding: 1rem;
        border-radius: 5px;
        border-left: 4px solid #ffc107;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Main Header
st.markdown("""
<div class="main-header">
    <h1>🎬 Professional Script Generator</h1>
    <p>Million Dollar Script Writer ke jaisa Research aur Script Creation</p>
</div>
""", unsafe_allow_html=True)

# Functions
@st.cache_data(ttl=3600)
def search_youtube_videos(topic, max_results=20):
    """YouTube se related videos search karne ke liye"""
    try:
        search_url = "https://www.googleapis.com/youtube/v3/search"
        params = {
            'part': 'snippet',
            'q': topic,
            'type': 'video',
            'maxResults': max_results,
            'order': 'relevance',
            'key': YOUTUBE_API_KEY,
            'publishedAfter': (datetime.now() - timedelta(days=365)).isoformat() + 'Z'
        }
        
        response = requests.get(search_url, params=params)
        data = response.json()
        
        videos = []
        if 'items' in data:
            for item in data['items']:
                video_data = {
                    'title': item['snippet']['title'],
                    'description': item['snippet']['description'][:500],
                    'video_id': item['id']['videoId'],
                    'channel': item['snippet']['channelTitle'],
                    'published_at': item['snippet']['publishedAt']
                }
                videos.append(video_data)
        
        return videos
    except Exception as e:
        st.error(f"YouTube search mein error: {str(e)}")
        return []

@st.cache_data(ttl=3600)
def search_google_articles(topic, num_results=15):
    """Google se related articles search karne ke liye"""
    try:
        search_url = "https://www.googleapis.com/customsearch/v1"
        params = {
            'key': GOOGLE_CUSTOM_SEARCH_API_KEY,
            'cx': GOOGLE_CSE_ID,
            'q': topic,
            'num': num_results,
            'dateRestrict': 'y1'  # Last 1 year
        }
        
        response = requests.get(search_url, params=params)
        data = response.json()
        
        articles = []
        if 'items' in data:
            for item in data['items']:
                article_data = {
                    'title': item['title'],
                    'snippet': item['snippet'],
                    'link': item['link'],
                    'source': item.get('displayLink', 'Unknown')
                }
                articles.append(article_data)
        
        return articles
    except Exception as e:
        st.error(f"Google search mein error: {str(e)}")
        return []

def get_video_transcript_summary(video_data):
    """Video data se key points extract karne ke liye"""
    summary = f"""
    Title: {video_data['title']}
    Channel: {video_data['channel']}
    Description: {video_data['description']}
    """
    return summary

def create_research_prompt(topic, youtube_videos, articles):
    """Research data se comprehensive prompt banane ke liye"""
    prompt = f"""
    Topic: {topic}
    
    YOUTUBE RESEARCH DATA:
    """
    
    for i, video in enumerate(youtube_videos[:10], 1):
        prompt += f"""
        Video {i}:
        Title: {video['title']}
        Channel: {video['channel']}
        Description: {video['description']}
        
        """
    
    prompt += "\nARTICLES RESEARCH DATA:\n"
    
    for i, article in enumerate(articles[:10], 1):
        prompt += f"""
        Article {i}:
        Title: {article['title']}
        Source: {article['source']}
        Summary: {article['snippet']}
        
        """
    
    return prompt

def generate_script_with_gemini(topic, research_data):
    """Gemini AI se professional script generate karne ke liye"""
    try:
        model = genai.GenerativeModel('gemini-1.5-pro')
        
        script_prompt = f"""
        Aap ek million dollar freelance script writer hain jo top YouTube creators ke liye scripts create karte hain.
        
        TASK: "{topic}" pe ek 30-minute ka engaging, informative aur professional script create kariye.
        
        RESEARCH DATA:
        {research_data}
        
        SCRIPT CREATION GUIDELINES:
        1. Script should be 3000+ words (30 minutes speaking time)
        2. Paragraph format mein likhiye - NO headings, NO bullet points
        3. Natural conversation style mein likhiye
        4. Hook se start kariye jo audience ko grab kare
        5. Research data se authentic facts aur statistics use kariye
        6. Storytelling elements include kariye
        7. Audience engagement techniques use kariye
        8. Call-to-action se end kariye
        9. Flow natural aur smooth hona chahiye
        10. Every paragraph should connect seamlessly with the next
        
        SCRIPT STRUCTURE (but don't use headings):
        - Strong opening hook (2-3 paragraphs)
        - Problem/topic introduction with statistics (3-4 paragraphs)
        - Main content with multiple angles and perspectives (15-20 paragraphs)
        - Real examples and case studies (5-7 paragraphs)
        - Actionable insights and solutions (4-5 paragraphs)
        - Strong conclusion with call-to-action (2-3 paragraphs)
        
        LANGUAGE: Mix of English and Urdu words (jaise aap normally baat karte hain)
        
        TONE: Conversational, authoritative but friendly, engaging
        
        START SCRIPT CREATION NOW:
        """
        
        response = model.generate_content(script_prompt)
        return response.text
        
    except Exception as e:
        st.error(f"Script generation mein error: {str(e)}")
        return None

# Main Interface
st.sidebar.header("🎯 Script Configuration")
topic = st.sidebar.text_input(
    "Script Topic Enter Kariye:",
    placeholder="e.g., How to make money online in 2024",
    help="Detailed topic enter kariye jis pe script chahiye"
)

research_depth = st.sidebar.selectbox(
    "Research Depth:",
    ["Deep Research (20 videos + 15 articles)", "Medium Research (15 videos + 10 articles)", "Quick Research (10 videos + 8 articles)"]
)

script_length = st.sidebar.selectbox(
    "Script Length:",
    ["30 Minutes (3000+ words)", "20 Minutes (2000+ words)", "15 Minutes (1500+ words)"]
)

# Advanced Options
with st.sidebar.expander("🔧 Advanced Options"):
    include_stats = st.checkbox("Include Statistics", value=True)
    include_examples = st.checkbox("Include Real Examples", value=True)
    include_trends = st.checkbox("Include Latest Trends", value=True)
    include_cta = st.checkbox("Include Call-to-Action", value=True)

# Main Content Area
col1, col2 = st.columns([2, 1])

with col1:
    if st.button("🚀 Generate Professional Script", type="primary"):
        if not topic:
            st.error("Pehle topic enter kariye!")
        else:
            # Progress tracking
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Research configuration
            if research_depth == "Deep Research (20 videos + 15 articles)":
                video_count, article_count = 20, 15
            elif research_depth == "Medium Research (15 videos + 10 articles)":
                video_count, article_count = 15, 10
            else:
                video_count, article_count = 10, 8
            
            # Step 1: YouTube Research
            status_text.text("🎥 YouTube videos research kar rahe hain...")
            progress_bar.progress(20)
            youtube_videos = search_youtube_videos(topic, video_count)
            
            if youtube_videos:
                st.markdown(f"""
                <div class="progress-info">
                    ✅ YouTube Research Complete: {len(youtube_videos)} videos found
                </div>
                """, unsafe_allow_html=True)
            
            # Step 2: Google Articles Research  
            status_text.text("📰 Articles aur blogs research kar rahe hain...")
            progress_bar.progress(40)
            articles = search_google_articles(topic, article_count)
            
            if articles:
                st.markdown(f"""
                <div class="progress-info">
                    ✅ Articles Research Complete: {len(articles)} articles found
                </div>
                """, unsafe_allow_html=True)
            
            # Step 3: Compile Research Data
            status_text.text("🔍 Research data compile kar rahe hain...")
            progress_bar.progress(60)
            research_data = create_research_prompt(topic, youtube_videos, articles)
            
            # Step 4: Generate Script
            status_text.text("✍️ Professional script generate kar rahe hain...")
            progress_bar.progress(80)
            
            script = generate_script_with_gemini(topic, research_data)
            
            progress_bar.progress(100)
            status_text.text("✅ Script generation complete!")
            
            if script:
                # Display Script
                st.markdown("## 📝 Generated Script")
                st.markdown(f"""
                <div class="script-container">
                    <h3>Topic: {topic}</h3>
                    <p><strong>Length:</strong> ~{len(script.split())} words ({len(script.split())//100} minutes reading time)</p>
                    <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Script Content
                st.markdown("### Script Content:")
                st.text_area("Generated Script:", script, height=600, help="Script copy kariye aur use kariye")
                
                # Download option
                st.download_button(
                    label="📥 Download Script as Text File",
                    data=script,
                    file_name=f"script_{topic.replace(' ', '_')}.txt",
                    mime="text/plain"
                )
            
            else:
                st.error("Script generate nahi ho saki. Please try again!")

with col2:
    st.markdown("### 📊 Research Preview")
    
    # Sample research display (when script is being generated)
    if 'youtube_videos' in locals() and youtube_videos:
        with st.expander("🎥 YouTube Research"):
            for i, video in enumerate(youtube_videos[:5], 1):
                st.write(f"**{i}.** {video['title']}")
                st.write(f"*Channel: {video['channel']}*")
                st.write("---")
    
    if 'articles' in locals() and articles:
        with st.expander("📰 Articles Research"):
            for i, article in enumerate(articles[:5], 1):
                st.write(f"**{i}.** {article['title']}")
                st.write(f"*Source: {article['source']}*")
                st.write("---")

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666;">
    <p>🎬 Professional Script Generator - Creating Million Dollar Scripts</p>
    <p>Research-based • AI-powered • Professional Quality</p>
</div>
""", unsafe_allow_html=True)

# Usage Instructions
with st.expander("📖 How to Use This App"):
    st.markdown("""
    ### Script Generation Process:
    
    1. **Topic Input**: Apna script topic detail mein enter kariye
    2. **Research Configuration**: Research depth aur script length select kariye
    3. **Generate Script**: Button click kariye aur wait kariye
    
    ### Research Process:
    - YouTube se relevant videos search karega
    - Google se articles aur blogs dhundega
    - Social media trends analyze karega
    - Latest statistics gather karega
    
    ### Script Quality:
    - Professional freelancer quality
    - 30 minutes ka detailed content
    - Research-based authentic information
    - Engaging conversation style
    - No headings - paragraph format
    
    ### Advanced Features:
    - Real-time research
    - Multi-source data compilation
    - AI-powered script generation
    - Customizable length and depth
    - Download functionality
    """)

# API Status Check
with st.expander("🔧 API Status Check"):
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("Test YouTube API"):
            try:
                test_videos = search_youtube_videos("test", 1)
                if test_videos:
                    st.success("✅ YouTube API Working")
                else:
                    st.error("❌ YouTube API Error")
            except:
                st.error("❌ YouTube API Error")
    
    with col2:
        if st.button("Test Google Search API"):
            try:
                test_articles = search_google_articles("test", 1)
                if test_articles:
                    st.success("✅ Google API Working")
                else:
                    st.error("❌ Google API Error")
            except:
                st.error("❌ Google API Error")
    
    with col3:
        if st.button("Test Gemini API"):
            try:
                model = genai.GenerativeModel('gemini-1.5-pro')
                response = model.generate_content("Hello")
                if response:
                    st.success("✅ Gemini API Working")
                else:
                    st.error("❌ Gemini API Error")
            except:
                st.error("❌ Gemini API Error")
                          
