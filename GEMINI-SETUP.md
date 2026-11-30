# Standalone Gemini video studio

This repository is independent of CSC and cartoon-studio. Do not share credentials or deployments with them.

## Local setup
Install Git, Node.js 20+, Python 3.11+ and FFmpeg 7+. In Git Bash or a Linux terminal:

```sh
git clone https://github.com/laxmi844580-maker/lemo-opuscar.git
cd lemo-opuscar
sh plugin/skills/lemo-opuscar/scripts/setup.sh deps voice music
npm install -g @google/gemini-cli
gemini
```

Authenticate Gemini CLI using its supported login flow. Never commit API keys. A Gemini subscription does not guarantee API quota.

Ask Gemini to read AGENTS.md, DIRECTOR.md, TECHNIQUE.md and the selected styles/<slug>/STYLE.md. Create an original 30-second vertical 1080x1920 English-language cartoon film under films/, render and verify the MP4. Use local tools and original or appropriately licensed assets. Do not publish automatically.

Gemini compatibility is experimental; this guide does not install dependencies remotely or confirm a successful render.
