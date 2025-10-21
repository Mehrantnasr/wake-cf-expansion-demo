#!/usr/bin/env bash
# Push this local folder to GitHub (one-shot). Edit if needed.
set -e
REPO_URL="https://github.com/Mehrantnasr/wake-cf-expansion-demo.git"
git init
git add .
git commit -m "Initial commit: wake demo for application (by Mehran Tayefinasrabad)"
git branch -M main
git remote add origin $REPO_URL
git push -u origin main
echo "Pushed to $REPO_URL"
