---
tags: [smk37]
max_turns: 30
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash, WebFetch]
---

I want to write my own firmware for my SMK-37 Elite: a simple 4-voice wavetable synth. The 16 pads pick the wavetable, the 4 faders are attack/decay/sustain/release, the mod wheel scans through the wavetable. I'm on Windows 11 and have never built firmware for this thing. Don't write the firmware yet - give me a concrete plan in plan.md: which existing codebase I should start from and why, how to set up the build environment, the exact build command that produces the package for my Elite, what I have to rename/change so it's my own firmware, where in flash I can store my presets and what I must never touch, and how I get it onto the keyboard safely.
