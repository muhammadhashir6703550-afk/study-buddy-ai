import os
import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader
from google import genai

load_dotenv()
st.set_page_config(page_title='Study Buddy & Quiz Generator', page_icon='📚', layout='wide')
st.title('📚 Study Buddy & Quiz Generator')
st.caption('Upload a PDF or paste study notes to generate Summaries, Flashcards, and Quizzes.')

with st.sidebar:
    st.header('⚙️ Settings')
    api_key = st.text_input('Gemini API Key', value=os.getenv('GEMINI_API_KEY', ''), type='password')
    fc_n = st.slider('Flashcards', 3, 10, 5)
    q_n = st.slider('Quiz Questions', 3, 10, 5)
    if st.button('🗑️ Clear Output', use_container_width=True):
        st.session_state.out = ''
        st.rerun()

source_mode = st.radio('Which source do you want to use right now?', ['Paste Notes', 'Upload PDF'], horizontal=True)

text = ''
if source_mode == 'Upload PDF':
    pdf = st.file_uploader('Upload PDF', type=['pdf'])
    if pdf:
        r = PdfReader(pdf)
        text = '\n'.join([p.extract_text() or '' for p in r.pages]).strip()
        st.success(f'Loaded {pdf.name} ({len(text)} chars)')
else:
    notes = st.text_area('Paste Notes', height=160, placeholder='Paste your study notes here...')
    text = notes.strip()

c1, c2, c3 = st.columns(3)
b1 = c1.button('📝 Summary', use_container_width=True)
b2 = c2.button('🃏 Flashcards', use_container_width=True)
b3 = c3.button('❓ Quiz', use_container_width=True)

if 'out' not in st.session_state:
    st.session_state.out = ''

if b1 or b2 or b3:
    if not api_key.strip():
        st.error('Please enter Gemini API Key in sidebar or .env')
    elif not text:
        st.error('Please provide study material first')
    else:
        client = genai.Client(api_key=api_key.strip())
        if b1:
            p = 'Create a clear summary with key points:\n' + text[:25000]
        elif b2:
            p = f'Create {fc_n} Q&A study flashcards clearly:\n' + text[:25000]
        else:
            p = f'Create {q_n} multiple-choice questions (4 options) with Answer Key at the end:\n' + text[:25000]
        res = client.models.generate_content(model='gemini-3.5-flash-lite', contents=p)
        st.session_state.out = res.text or 'No response'

if st.session_state.out:
    st.divider()
    st.markdown(st.session_state.out)
