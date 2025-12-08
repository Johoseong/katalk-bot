#!/bin/bash

# 디렉토리 구조 생성
mkdir -p app/{api,core,services,models,chains}
mkdir -p tests
mkdir -p data

# __init__.py 파일 생성
touch app/__init__.py
touch app/api/__init__.py
touch app/core/__init__.py
touch app/services/__init__.py
touch app/models/__init__.py
touch app/chains/__init__.py

# .env 파일 생성
cat > .env << 'ENV'
# API Keys
OPENAI_API_KEY=your_openai_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here

# Server Config
HOST=0.0.0.0
PORT=9000
DEBUG=True

# Database
DATABASE_URL=sqlite:///./kakao_bot.db
ENV

# .gitignore 생성
cat > .gitignore << 'IGNORE'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo
.DS_Store

# Project
.env
*.db
*.log
data/
IGNORE

echo "✅ 프로젝트 구조 생성 완료!"
