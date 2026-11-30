#!/usr/bin/env bash
# 1) Create an empty repo named EGROF at https://github.com/new (no README/license)
# 2) Run this script from inside the EGROF folder
set -e
git init
git add .
git commit -m "Initial commit: EGROF notebooks, data, literature review, results, paper, docs"
git branch -M main
git remote add origin https://github.com/Swagata21-ai/EGROF.git
git push -u origin main
