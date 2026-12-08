---
title: A newsroom run by GitHub issues
date: 2026-10-15
summary: A satire news site for friends. You open an issue with a story idea, and a finished article goes live a minute later.
role: Design, build
tools: Python, GitHub Actions, Gemini API
link: ""
image: ""
image_alt: ""
draft: false
---
## The idea

My friends and I wanted our own fake newspaper, in the style of The Onion. Writing full stories by hand was too much work, so I automated the newsroom.

## How it works

1. Someone opens a GitHub issue. The title is the story idea.
2. A GitHub Actions workflow sends the idea to Google's Gemini API, which writes the story.
3. The workflow saves the story as a Markdown file, rebuilds the site, and replies on the issue with the link.
4. Replying on the issue rewrites the story, swaps the photo or takes it down.

## What I learned

- Workflows triggered by a bot's own commits don't trigger other workflows. The newsroom has to start the deploy itself.
- Free services disappear. The first version used GitHub Models, which was retired partway through, so the robot now discovers available models on its own.
- Everything runs on free tiers. The only cost is the domain.
