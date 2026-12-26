#!/bin/bash
# copy built site into the GitHub repo clone and push
set -e
cd /home/claude/albertmochi
find . -mindepth 1 -maxdepth 1 ! -name .git ! -name README.md -exec rm -rf {} +
cp -r /home/claude/site/dist/. ./
mkdir -p source/episodes && cp /home/claude/site/build.py /home/claude/site/worksheet.py /home/claude/site/site.json /home/claude/site/imgs.py source/ && cp /home/claude/site/episodes/*.py source/episodes/ && mkdir -p source/ws && cp /home/claude/site/ws/*.py source/ws/ && mkdir -p source/transcripts && cp /home/claude/site/transcripts/*.json source/transcripts/ && cp /home/claude/site/extract_tx.py /home/claude/site/numwords.py /home/claude/site/frames.py /home/claude/site/info_pages.py /home/claude/site/deploy.sh source/
git add -A
git -c user.name="Albert & Mochi" -c user.email="szewang2805@users.noreply.github.com" commit -qm "${1:-Update site}" || true
git push -q
git log --oneline | head -1
