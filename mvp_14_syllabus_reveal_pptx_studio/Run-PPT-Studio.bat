@echo off
cd /d "%~dp0"
python -c "import streamlit, pptx" 2>nul || pip install streamlit python-pptx pypdf python-docx
streamlit run ppt_studio.py
pause
