#!/usr/bin/env python3
"""Build self-contained AI & Embodied AI Briefing HTML (outputs index.html alongside itself)."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
ARCHIVE_JSON = BASE / "briefing_archive.json"
OUT_HTML = BASE / "index.html"

TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>AI 与具身智能前沿简报站</title>
<style>
  :root {
    --bg: #F8F7F3; --surface: #FFFFFF; --surface-subtle: #F2F0EA;
    --ink: #171715; --ink-secondary: #4E4D47; --ink-muted: #7B7970;
    --rule: #E3DFD6; --rule-strong: #CBC5B8;
    --accent: #B3422B; --accent-soft: #F7ECE9;
    --metric-bg: #F3F1EC; --metric-ink: #2B2A26;
    --mark-bg: #F8E3B4; --mark-ink: #1F1C16;
    --cat-llm-bg: #EEF2F5; --cat-llm-ink: #274C66;
    --cat-embodied-bg: #F5EFEA; --cat-embodied-ink: #8C4128;
    --cat-robotics-bg: #EEF3EF; --cat-robotics-ink: #2C5A3C;
    --cat-papers-bg: #F3EFF5; --cat-papers-ink: #52396A;
    --overlay: rgba(18, 18, 16, 0.42);
    --drawer-shadow: -12px 0 40px rgba(0, 0, 0, 0.14);
    --font-serif: "Noto Serif SC", "Songti SC", "STSong", "Georgia", "Times New Roman", serif;
    --font-sans: "Inter", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    --font-mono: "JetBrains Mono", "SFMono-Regular", Menlo, Monaco, Consolas, monospace;
  }
  [data-theme="dark"] {
    --bg: #111110; --surface: #181816; --surface-subtle: #20201D;
    --ink: #ECE8DF; --ink-secondary: #B8B3A8; --ink-muted: #868277;
    --rule: #2A2925; --rule-strong: #3E3C36;
    --accent: #DF6F57; --accent-soft: #2D1E1A;
    --metric-bg: #22221E; --metric-ink: #DDD8CE;
    --mark-bg: #5B4A21; --mark-ink: #FFF4D6;
    --cat-llm-bg: #1C2832; --cat-llm-ink: #9AC2DE;
    --cat-embodied-bg: #2D201B; --cat-embodied-ink: #E6A38A;
    --cat-robotics-bg: #1B2920; --cat-robotics-ink: #9AD0AC;
    --cat-papers-bg: #261E2E; --cat-papers-ink: #C8AEE0;
    --overlay: rgba(0, 0, 0, 0.65);
    --drawer-shadow: -12px 0 44px rgba(0, 0, 0, 0.45);
  }
  *, *::before, *::after { box-sizing: border-box; }
  html { scroll-behavior: smooth; -webkit-font-smoothing: antialiased; }
  body { margin: 0; background: var(--bg); color: var(--ink); font-family: var(--font-sans); font-size: 15px; line-height: 1.7; transition: background-color 0.2s ease, color 0.2s ease; overflow-x: hidden; }
  body.drawer-open { overflow: hidden; }
  a { color: var(--accent); text-decoration: none; border-bottom: 1px solid transparent; transition: border-color 0.15s ease, opacity 0.15s ease; }
  a:hover { border-bottom-color: var(--accent); }
  mark { background: var(--mark-bg); color: var(--mark-ink); padding: 0 2px; border-radius: 2px; }
  .page-shell { max-width: 1120px; margin: 0 auto; padding: 0 24px 72px; }
  .masthead { border-bottom: 2px solid var(--ink); padding: 28px 0 20px; margin-bottom: 20px; }
  .masthead-top { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 14px; font-family: var(--font-mono); font-size: 11.5px; letter-spacing: 0.04em; color: var(--ink-muted); text-transform: uppercase; }
  .masthead-meta-left { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
  .dot-sep { opacity: 0.45; }
  .theme-btn { appearance: none; background: transparent; border: 1px solid var(--rule-strong); color: var(--ink-secondary); font-family: var(--font-sans); font-size: 12px; padding: 5px 11px; border-radius: 999px; cursor: pointer; display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }
  .theme-btn:hover { border-color: var(--ink); color: var(--ink); background: var(--surface-subtle); }
  .masthead-title { margin: 0; font-family: var(--font-serif); font-size: clamp(28px, 4.2vw, 40px); font-weight: 700; letter-spacing: -0.02em; line-height: 1.18; color: var(--ink); }
  .masthead-sub { margin: 10px 0 0; font-size: 14.5px; color: var(--ink-secondary); max-width: 720px; line-height: 1.6; }
  .toolbar { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 14px; padding-bottom: 18px; border-bottom: 1px solid var(--rule); margin-bottom: 24px; }
  .mode-tabs { display: inline-flex; background: var(--surface-subtle); padding: 3px; border-radius: 8px; border: 1px solid var(--rule); }
  .mode-tab { appearance: none; border: none; background: transparent; color: var(--ink-secondary); font-family: var(--font-sans); font-size: 13.5px; font-weight: 500; padding: 6px 14px; border-radius: 6px; cursor: pointer; display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }
  .mode-tab:hover { color: var(--ink); }
  .mode-tab.active { background: var(--surface); color: var(--ink); font-weight: 600; box-shadow: 0 1px 2px rgba(0, 0, 0, 0.06); }
  .tab-count { font-family: var(--font-mono); font-size: 11px; color: var(--ink-muted); }
  .mode-tab.active .tab-count { color: var(--accent); }
  .search-wrap { position: relative; flex: 1 1 240px; max-width: 340px; }
  .search-icon { position: absolute; left: 11px; top: 50%; transform: translateY(-50%); color: var(--ink-muted); pointer-events: none; display: flex; align-items: center; }
  .search-input { width: 100%; appearance: none; background: var(--surface); border: 1px solid var(--rule-strong); border-radius: 8px; padding: 8px 34px 8px 34px; font-family: var(--font-sans); font-size: 13.5px; color: var(--ink); outline: none; }
  .search-input:focus { border-color: var(--accent); box-shadow: 0 0 0 2px var(--accent-soft); }
  .search-clear { position: absolute; right: 8px; top: 50%; transform: translateY(-50%); appearance: none; border: none; background: transparent; color: var(--ink-muted); cursor: pointer; font-size: 16px; line-height: 1; padding: 4px; border-radius: 4px; display: none; }
  .search-clear.visible { display: inline-flex; }
  .filter-strip { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px; margin-bottom: 28px; }
  .cat-pills { display: flex; flex-wrap: wrap; gap: 8px; }
  .cat-pill { appearance: none; border: 1px solid var(--rule); background: var(--surface); color: var(--ink-secondary); font-family: var(--font-sans); font-size: 13px; padding: 5px 12px; border-radius: 999px; cursor: pointer; display: inline-flex; align-items: center; gap: 5px; white-space: nowrap; }
  .cat-pill:hover { border-color: var(--rule-strong); color: var(--ink); }
  .cat-pill.active { background: var(--ink); border-color: var(--ink); color: var(--surface); }
  .cat-pill .pill-num { font-family: var(--font-mono); font-size: 11px; opacity: 0.72; }
  .status-line { font-family: var(--font-mono); font-size: 12px; color: var(--ink-muted); }
  .layout { display: grid; grid-template-columns: 236px minmax(0, 1fr); gap: 44px; align-items: start; }
  .archive-rail { position: sticky; top: 24px; }
  .rail-heading { font-family: var(--font-mono); font-size: 11px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--ink-muted); margin: 0 0 12px; padding-bottom: 8px; border-bottom: 1px solid var(--rule); }
  .issue-list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 4px; }
  .issue-btn { width: 100%; text-align: left; appearance: none; border: 1px solid transparent; background: transparent; padding: 9px 10px; border-radius: 6px; cursor: pointer; color: var(--ink-secondary); display: block; }
  .issue-btn:hover { background: var(--surface-subtle); color: var(--ink); }
  .issue-btn.active { background: var(--surface); border-color: var(--rule-strong); color: var(--ink); }
  .issue-btn.active .issue-no { color: var(--accent); }
  .issue-btn-top { display: flex; align-items: baseline; justify-content: space-between; gap: 8px; font-family: var(--font-mono); font-size: 12px; }
  .issue-no { font-weight: 600; color: var(--ink-muted); }
  .issue-date-text { font-weight: 500; color: inherit; }
  .issue-count { font-size: 11px; color: var(--ink-muted); }
  .issue-btn-sub { margin-top: 3px; font-size: 12px; line-height: 1.4; color: var(--ink-muted); display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
  .rail-footer { margin-top: 20px; padding-top: 14px; border-top: 1px solid var(--rule); font-size: 12px; line-height: 1.55; color: var(--ink-muted); }
  .content-col { min-width: 0; }
  .issue-block { margin-bottom: 48px; }
  .issue-block:last-child { margin-bottom: 0; }
  .issue-header { padding-bottom: 18px; margin-bottom: 16px; border-bottom: 1px solid var(--rule-strong); }
  .issue-kicker { display: flex; align-items: center; flex-wrap: wrap; gap: 8px 12px; font-family: var(--font-mono); font-size: 12px; color: var(--accent); margin-bottom: 8px; }
  .issue-kicker-muted { color: var(--ink-muted); }
  .issue-headline { margin: 0; font-family: var(--font-serif); font-size: clamp(21px, 2.5vw, 26px); font-weight: 700; line-height: 1.32; letter-spacing: -0.015em; color: var(--ink); }
  .issue-deck { margin: 10px 0 0; font-size: 14.5px; color: var(--ink-secondary); line-height: 1.65; }
  .items-list { display: flex; flex-direction: column; gap: 0; }
  .item-card { position: relative; padding: 20px 14px; margin: 0 -14px; border-bottom: 1px solid var(--rule); border-radius: 8px; cursor: pointer; transition: background-color 0.16s ease; outline: none; }
  .item-card:hover { background: var(--surface); }
  .item-card:focus-visible { box-shadow: 0 0 0 2px var(--accent); }
  .item-card:hover .read-more-hint { color: var(--accent); transform: translateX(2px); }
  .item-meta { display: flex; align-items: center; flex-wrap: wrap; gap: 8px 10px; margin-bottom: 8px; }
  .cat-badge { font-size: 11.5px; font-weight: 600; padding: 2px 8px; border-radius: 4px; letter-spacing: 0.01em; white-space: nowrap; }
  .cat-llm { background: var(--cat-llm-bg); color: var(--cat-llm-ink); }
  .cat-embodied { background: var(--cat-embodied-bg); color: var(--cat-embodied-ink); }
  .cat-robotics { background: var(--cat-robotics-bg); color: var(--cat-robotics-ink); }
  .cat-papers { background: var(--cat-papers-bg); color: var(--cat-papers-ink); }
  .item-date { font-family: var(--font-mono); font-size: 12px; color: var(--ink-muted); }
  .media-pill { font-family: var(--font-mono); font-size: 11px; color: var(--ink-secondary); border: 1px solid var(--rule-strong); padding: 1px 7px; border-radius: 999px; background: var(--surface-subtle); white-space: nowrap; }
  .media-pill.video { color: var(--accent); border-color: var(--accent); background: var(--accent-soft); }
  .item-title { margin: 0 0 8px; font-size: 17.5px; font-weight: 650; line-height: 1.4; color: var(--ink); letter-spacing: -0.01em; }
  .item-summary { margin: 0; font-size: 14.5px; line-height: 1.72; color: var(--ink-secondary); }
  .metrics-row { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }
  .metric-chip { font-family: var(--font-mono); font-size: 11.5px; background: var(--metric-bg); color: var(--metric-ink); padding: 3px 8px; border-radius: 4px; border: 1px solid var(--rule); line-height: 1.4; }
  .item-footer { display: flex; align-items: center; flex-wrap: wrap; justify-content: space-between; gap: 8px 16px; margin-top: 12px; }
  .tag-list { display: flex; flex-wrap: wrap; gap: 6px; }
  .tag-item { font-size: 11.5px; color: var(--ink-muted); }
  .tag-item::before { content: "#"; opacity: 0.55; margin-right: 1px; }
  .read-more-hint { font-size: 12.5px; font-weight: 500; color: var(--ink-muted); white-space: nowrap; }
  .empty-state { background: var(--surface); border: 1px solid var(--rule); border-radius: 10px; padding: 40px 28px; text-align: left; }
  .empty-kicker { font-family: var(--font-mono); font-size: 11.5px; letter-spacing: 0.06em; text-transform: uppercase; color: var(--accent); margin: 0 0 10px; }
  .empty-title { margin: 0 0 10px; font-family: var(--font-serif); font-size: 24px; font-weight: 700; color: var(--ink); }
  .empty-desc { margin: 0 0 22px; font-size: 14.5px; line-height: 1.72; color: var(--ink-secondary); max-width: 600px; }
  .weekly-blueprint { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 12px; margin-top: 8px; }
  .bp-card { padding: 14px 16px; border: 1px solid var(--rule); border-radius: 6px; background: var(--surface-subtle); }
  .bp-num { font-family: var(--font-mono); font-size: 11px; color: var(--accent); margin-bottom: 4px; }
  .bp-title { font-size: 14px; font-weight: 600; color: var(--ink); margin-bottom: 4px; }
  .bp-desc { font-size: 12.5px; color: var(--ink-muted); line-height: 1.5; }
  .reset-btn { appearance: none; background: var(--ink); color: var(--surface); border: none; font-family: var(--font-sans); font-size: 13px; padding: 7px 14px; border-radius: 6px; cursor: pointer; margin-top: 8px; }
  .drawer-backdrop { position: fixed; inset: 0; background: var(--overlay); z-index: 90; opacity: 0; pointer-events: none; transition: opacity 0.22s ease; }
  .drawer-backdrop.open { opacity: 1; pointer-events: auto; }
  .drawer-panel { position: fixed; top: 0; right: 0; bottom: 0; width: min(720px, 100vw); background: var(--bg); border-left: 1px solid var(--rule-strong); box-shadow: var(--drawer-shadow); z-index: 100; display: flex; flex-direction: column; transform: translateX(100%); transition: transform 0.26s cubic-bezier(0.22, 1, 0.36, 1); }
  .drawer-panel.open { transform: translateX(0); }
  .drawer-header { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 14px 24px; border-bottom: 1px solid var(--rule); background: var(--surface); flex-shrink: 0; }
  .drawer-nav { display: flex; align-items: center; gap: 8px; }
  .nav-btn { appearance: none; background: var(--surface-subtle); border: 1px solid var(--rule-strong); color: var(--ink-secondary); font-family: var(--font-sans); font-size: 12.5px; padding: 5px 11px; border-radius: 6px; cursor: pointer; white-space: nowrap; }
  .nav-btn:disabled { opacity: 0.38; cursor: not-allowed; }
  .drawer-pos { font-family: var(--font-mono); font-size: 11.5px; color: var(--ink-muted); margin-left: 4px; }
  .close-btn { appearance: none; background: transparent; border: 1px solid var(--rule-strong); color: var(--ink-secondary); width: 32px; height: 32px; border-radius: 6px; cursor: pointer; font-size: 18px; line-height: 1; display: inline-flex; align-items: center; justify-content: center; }
  .drawer-body { flex: 1 1 auto; overflow-y: auto; padding: 28px 32px 44px; -webkit-overflow-scrolling: touch; }
  .drawer-kicker { display: flex; align-items: center; flex-wrap: wrap; gap: 8px 12px; margin-bottom: 12px; }
  .drawer-title { margin: 0 0 18px; font-family: var(--font-serif); font-size: clamp(22px, 3vw, 28px); font-weight: 700; line-height: 1.3; letter-spacing: -0.015em; color: var(--ink); }
  .tldr-box { background: var(--accent-soft); border-left: 3px solid var(--accent); padding: 14px 18px; border-radius: 0 6px 6px 0; margin-bottom: 24px; }
  .tldr-label { font-family: var(--font-mono); font-size: 11px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--accent); font-weight: 600; margin-bottom: 4px; }
  .tldr-text { margin: 0; font-size: 15px; font-weight: 500; line-height: 1.65; color: var(--ink); }
  .media-stage { margin-bottom: 26px; }
  .video-poster-card { position: relative; display: block; width: 100%; aspect-ratio: 16 / 9; border-radius: 10px; overflow: hidden; background: #181715; border: 1px solid var(--rule-strong); text-decoration: none; color: #F8F7F3; transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease; }
  .video-poster-card:hover { transform: translateY(-1px); box-shadow: 0 10px 26px rgba(0, 0, 0, 0.18); border-color: var(--accent); }
  .video-poster-card img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; display: block; transition: transform 0.35s ease; }
  .video-poster-card:hover img { transform: scale(1.03); }
  .video-poster-scrim { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(18,17,15,0.18) 0%, rgba(18,17,15,0.32) 50%, rgba(18,17,15,0.84) 100%); pointer-events: none; }
  .video-play-btn { position: absolute; top: 46%; left: 50%; transform: translate(-50%, -50%); width: 64px; height: 64px; border-radius: 999px; background: rgba(179, 66, 43, 0.94); border: 2px solid rgba(255, 255, 255, 0.9); display: flex; align-items: center; justify-content: center; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35); }
  .video-play-btn svg { width: 24px; height: 24px; margin-left: 3px; fill: #FFFFFF; }
  .video-poster-meta { position: absolute; left: 0; right: 0; bottom: 0; padding: 14px 16px; display: flex; align-items: flex-end; justify-content: space-between; gap: 12px; }
  .video-poster-text { min-width: 0; }
  .video-poster-kicker { font-size: 11px; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; color: rgba(248, 247, 243, 0.82); margin-bottom: 3px; }
  .video-poster-title { font-size: 14px; font-weight: 600; line-height: 1.35; color: #FFFFFF; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .video-poster-cta { flex-shrink: 0; display: inline-flex; align-items: center; gap: 5px; padding: 7px 12px; border-radius: 999px; background: rgba(255, 255, 255, 0.95); color: #1A1917; font-size: 12px; font-weight: 600; white-space: nowrap; }
  .video-poster-note { font-size: 11.5px; color: var(--ink-muted); }
  .media-caption-bar { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px; margin-top: 8px; font-size: 12.5px; color: var(--ink-muted); }
  .img-gallery { display: flex; flex-direction: column; gap: 14px; margin-top: 14px; }
  .img-gallery:first-child { margin-top: 0; }
  .img-figure { margin: 0; background: var(--surface); border: 1px solid var(--rule); border-radius: 8px; overflow: hidden; }
  .img-figure img { display: block; width: 100%; max-height: 360px; object-fit: contain; background: #FFFFFF; padding: 6px; }
  [data-theme="dark"] .img-figure img { background: #ECEAE4; }
  .img-figure figcaption { padding: 8px 12px; font-size: 12px; color: var(--ink-muted); border-top: 1px solid var(--rule); background: var(--surface-subtle); }
  .fallback-visual { background: var(--surface); border: 1px solid var(--rule-strong); border-radius: 8px; padding: 18px 20px; position: relative; overflow: hidden; }
  .fallback-inner { position: relative; z-index: 1; }
  .fallback-label { font-family: var(--font-mono); font-size: 11px; letter-spacing: 0.06em; text-transform: uppercase; color: var(--ink-muted); margin-bottom: 12px; }
  .fallback-metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; }
  .fm-card { background: var(--bg); border: 1px solid var(--rule); border-radius: 6px; padding: 10px 12px; }
  .fm-val { font-family: var(--font-mono); font-size: 14px; font-weight: 600; color: var(--accent); line-height: 1.35; }
  .fm-note { font-size: 11.5px; color: var(--ink-muted); margin-top: 3px; line-height: 1.4; }
  .detail-section { margin-bottom: 24px; }
  .detail-heading { margin: 0 0 10px; font-family: var(--font-serif); font-size: 17px; font-weight: 700; color: var(--ink); padding-bottom: 6px; border-bottom: 1px solid var(--rule); }
  .detail-p { margin: 0; font-size: 14.5px; line-height: 1.78; color: var(--ink-secondary); }
  .detail-list { margin: 0; padding-left: 18px; color: var(--ink-secondary); font-size: 14.5px; line-height: 1.78; }
  .detail-list li { margin-bottom: 8px; }
  .comp-table { width: 100%; border-collapse: collapse; font-size: 13.5px; background: var(--surface); border: 1px solid var(--rule); border-radius: 8px; overflow: hidden; }
  .comp-table th, .comp-table td { text-align: left; padding: 10px 12px; border-bottom: 1px solid var(--rule); vertical-align: top; }
  .comp-table th { font-family: var(--font-mono); font-size: 11.5px; font-weight: 600; color: var(--ink-muted); background: var(--surface-subtle); }
  .comp-table tr:last-child td { border-bottom: none; }
  .comp-val { font-family: var(--font-mono); font-weight: 600; color: var(--accent); white-space: nowrap; }
  .drawer-sources { margin-top: 28px; padding-top: 18px; border-top: 1px solid var(--rule-strong); display: flex; flex-wrap: wrap; align-items: center; gap: 8px 10px; }
  .source-btn { display: inline-flex; align-items: center; gap: 5px; font-size: 13px; font-weight: 500; padding: 7px 14px; border-radius: 6px; border: 1px solid var(--rule-strong); background: var(--surface); color: var(--ink); }
  .source-btn:hover { border-color: var(--accent); color: var(--accent); background: var(--accent-soft); }
  @media (max-width: 820px) {
    .page-shell { padding: 0 16px 56px; }
    .layout { grid-template-columns: 1fr; gap: 24px; }
    .archive-rail { position: static; }
    .issue-list { flex-direction: row; overflow-x: auto; padding-bottom: 8px; gap: 8px; }
    .issue-list li { flex: 0 0 auto; }
    .issue-btn { min-width: 142px; border: 1px solid var(--rule); background: var(--surface); padding: 8px 10px; }
    .issue-btn-sub, .rail-footer { display: none; }
    .search-wrap { max-width: none; width: 100%; }
    .drawer-body { padding: 20px 18px 36px; }
    .drawer-header { padding: 12px 16px; }
    .item-card { padding: 18px 8px; margin: 0 -8px; }
    .comp-val { white-space: normal; }
  }
</style>
</head>
<body>
<div class="page-shell">
  <header class="masthead">
    <div class="masthead-top">
      <div class="masthead-meta-left">
        <span>Editorial Briefing</span><span class="dot-sep">/</span>
        <span id="masthead-updated">更新至 2026-12-24</span><span class="dot-sep">/</span>
        <span id="masthead-total">共 7 期</span>
      </div>
      <button type="button" class="theme-btn" id="theme-toggle" aria-label="切换浅色或深色主题">
        <span id="theme-icon">◐</span><span id="theme-label">深色</span>
      </button>
    </div>
    <h1 class="masthead-title" id="site-title">AI 与具身智能前沿简报站</h1>
    <p class="masthead-sub" id="site-subtitle">点击任意卡片即可展开完整白话解读、关键指标对比与实机演示视频/论文原图</p>
  </header>
  <nav class="toolbar" aria-label="简报导航与搜索">
    <div class="mode-tabs" role="tablist">
      <button type="button" class="mode-tab active" role="tab" aria-selected="true" data-mode="daily"><span>日报</span><span class="tab-count" id="count-daily">7</span></button>
      <button type="button" class="mode-tab" role="tab" aria-selected="false" data-mode="weekly"><span>周报</span><span class="tab-count" id="count-weekly">0</span></button>
    </div>
    <div class="search-wrap">
      <span class="search-icon" aria-hidden="true"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg></span>
      <input type="search" id="search-input" class="search-input" placeholder="搜索模型、论文、机器人、arXiv 编号…" autocomplete="off" />
      <button type="button" id="search-clear" class="search-clear" aria-label="清空搜索">×</button>
    </div>
  </nav>
  <div class="filter-strip" id="filter-strip">
    <div class="cat-pills" id="cat-pills" role="group" aria-label="板块筛选"></div>
    <div class="status-line" id="status-line"></div>
  </div>
  <main class="layout" id="main-layout">
    <aside class="archive-rail" id="archive-rail" aria-label="日期归档">
      <h2 class="rail-heading" id="rail-heading">日期归档</h2>
      <ul class="issue-list" id="issue-list"></ul>
      <div class="rail-footer" id="rail-footer"></div>
    </aside>
    <section class="content-col" id="content-col" aria-live="polite"></section>
  </main>
</div>
<div class="drawer-backdrop" id="drawer-backdrop" aria-hidden="true"></div>
<aside class="drawer-panel" id="drawer-panel" role="dialog" aria-modal="true" aria-labelledby="drawer-title" aria-hidden="true">
  <div class="drawer-header">
    <div class="drawer-nav">
      <button type="button" class="nav-btn" id="btn-prev" title="上一条 (←)">← 上一条</button>
      <button type="button" class="nav-btn" id="btn-next" title="下一条 (→)">下一条 →</button>
      <span class="drawer-pos" id="drawer-pos"></span>
    </div>
    <button type="button" class="close-btn" id="btn-close" aria-label="关闭详情 (ESC)">×</button>
  </div>
  <div class="drawer-body" id="drawer-body"></div>
</aside>
<script id="archive-data" type="application/json">__ARCHIVE_JSON__</script>
<script>
(function () {
  "use strict";
  const ARCHIVE = JSON.parse(document.getElementById("archive-data").textContent);
  const CAT_LABELS = {};
  (ARCHIVE.categories || []).forEach(c => { CAT_LABELS[c.id] = c.label; });
  const state = { mode: "daily", selectedDate: "all", category: "all", query: "", filteredFlat: [], activeIndex: -1 };
  const THEME_KEY = "ai_briefing_theme";
  function applyTheme(t) {
    document.documentElement.setAttribute("data-theme", t);
    document.getElementById("theme-label").textContent = t === "dark" ? "浅色" : "深色";
    document.getElementById("theme-icon").textContent = t === "dark" ? "○" : "◐";
  }
  let savedTheme = "light";
  try { const s = localStorage.getItem(THEME_KEY); if (s === "dark" || s === "light") savedTheme = s; } catch (e) {}
  applyTheme(savedTheme);
  document.getElementById("theme-toggle").addEventListener("click", () => {
    const n = (document.documentElement.getAttribute("data-theme") || "light") === "dark" ? "light" : "dark";
    applyTheme(n);
    try { localStorage.setItem(THEME_KEY, n); } catch (e) {}
  });
  function escapeHtml(str) {
    return String(str == null ? "" : str).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/'/g,"&#39;");
  }
  function highlightText(text, q) {
    const safe = escapeHtml(text);
    const trimmed = (q || "").trim();
    if (!trimmed) return safe;
    const esc = trimmed.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    return safe.replace(new RegExp("(" + esc + ")", "gi"), "<mark>$1</mark>");
  }
  function matchesQuery(item, issue, q) {
    if (!q) return true;
    const needle = q.toLowerCase();
    const d = item.detail || {};
    const hay = [item.title, item.summary, item.date, issue.date, CAT_LABELS[item.category] || "",
      (Array.isArray(item.metrics) ? item.metrics : []).join(" "),
      (Array.isArray(item.tags) ? item.tags : []).join(" "),
      d.tldr || "", d.background || "", d.takeaway || "",
      (Array.isArray(d.highlights) ? d.highlights : []).join(" "),
      (Array.isArray(item.sources) ? item.sources : []).map(s => s && s.label || "").join(" ")
    ].join(" ").toLowerCase();
    return hay.includes(needle);
  }
  function getActiveIssues() { return state.mode === "daily" ? (ARCHIVE.daily || []) : (ARCHIVE.weekly || []); }
  function updateMasthead() {
    const td = (ARCHIVE.daily || []).reduce((a, d) => a + (d.items || []).length, 0);
    const tw = (ARCHIVE.weekly || []).reduce((a, w) => a + (w.items || []).length, 0);
    document.getElementById("site-title").textContent = ARCHIVE.siteTitle;
    document.getElementById("site-subtitle").textContent = "点击任意卡片即可展开白话详情、技术拆解、关键对比数据与实机视频/论文原图";
    document.getElementById("masthead-updated").textContent = "更新至 " + ARCHIVE.lastUpdated;
    document.getElementById("masthead-total").textContent = "共 " + (ARCHIVE.daily || []).length + " 期日报 · " + (td + tw) + " 条收录";
    document.getElementById("count-daily").textContent = String((ARCHIVE.daily || []).length);
    document.getElementById("count-weekly").textContent = String((ARCHIVE.weekly || []).length);
    document.getElementById("rail-footer").textContent = ARCHIVE.timezoneNote;
  }
  function renderCategoryPills() {
    const container = document.getElementById("cat-pills");
    const issues = getActiveIssues();
    const scoped = state.selectedDate === "all" ? issues : issues.filter(i => i.date === state.selectedDate);
    const counts = { all: 0, llm: 0, embodied: 0, robotics: 0, papers: 0 };
    const q = state.query.trim();
    scoped.forEach(iss => (iss.items || []).forEach(it => {
      if (!matchesQuery(it, iss, q)) return;
      counts.all += 1;
      if (counts[it.category] !== undefined) counts[it.category] += 1;
    }));
    container.innerHTML = ARCHIVE.categories.map(cat =>
      `<button type="button" class="cat-pill${state.category === cat.id ? " active" : ""}" data-cat="${escapeHtml(cat.id)}"><span>${escapeHtml(cat.label)}</span><span class="pill-num">${counts[cat.id] || 0}</span></button>`
    ).join("");
    container.querySelectorAll(".cat-pill").forEach(btn => btn.addEventListener("click", () => { state.category = btn.dataset.cat; renderAll(); }));
  }
  function renderArchiveRail() {
    const list = document.getElementById("issue-list");
    const rail = document.getElementById("archive-rail");
    const issues = getActiveIssues();
    if (!issues.length) { rail.style.display = "none"; document.getElementById("main-layout").style.gridTemplateColumns = "1fr"; return; }
    rail.style.display = ""; document.getElementById("main-layout").style.gridTemplateColumns = "";
    const totalItems = issues.reduce((s, i) => s + (i.items || []).length, 0);
    const allBtn = `<li><button type="button" class="issue-btn${state.selectedDate === "all" ? " active" : ""}" data-date="all"><div class="issue-btn-top"><span class="issue-date-text">全部期数</span><span class="issue-count">${totalItems} 条</span></div><div class="issue-btn-sub">按时间倒序浏览全部 ${issues.length} 期归档</div></button></li>`;
    const btns = issues.map(iss => `<li><button type="button" class="issue-btn${state.selectedDate === iss.date ? " active" : ""}" data-date="${escapeHtml(iss.date)}"><div class="issue-btn-top"><span><span class="issue-no">No.${escapeHtml(iss.issueNo)}</span> ${escapeHtml(iss.date.slice(5))}</span><span class="issue-count">${(iss.items || []).length} 条</span></div><div class="issue-btn-sub">${escapeHtml(iss.headline)}</div></button></li>`).join("");
    list.innerHTML = allBtn + btns;
    list.querySelectorAll(".issue-btn").forEach(btn => btn.addEventListener("click", () => {
      state.selectedDate = btn.dataset.date; renderAll();
      if (window.innerWidth <= 820) document.getElementById("content-col").scrollIntoView({ behavior: "smooth", block: "start" });
    }));
  }
  function renderWeeklyPlaceholder(col) {
    document.getElementById("filter-strip").style.display = "none";
    document.getElementById("status-line").textContent = "";
    col.innerHTML = `<div class="empty-state"><p class="empty-kicker">Weekly Edition · 筹备中</p><h2 class="empty-title">首期周报将在下周一北京时间上午 9:00 左右自动收录</h2><p class="empty-desc">定时任务「汇总AI与具身智能周报」（美东 EST 周日 20:00 左右执行，对应北京时间周一上午 9:00 左右）已接入本站归档。</p><div class="weekly-blueprint"><div class="bp-card"><div class="bp-num">01</div><div class="bp-title">本周核心进展 Top 5</div><div class="bp-desc">提炼一周最具里程碑意义的模型、架构与真机突破。</div></div><div class="bp-card"><div class="bp-num">02</div><div class="bp-title">关键论文与开源精选</div><div class="bp-desc">整理核心方法、开源状态、关键基准指标与原文配图。</div></div><div class="bp-card"><div class="bp-num">03</div><div class="bp-title">机器人与产业大事</div><div class="bp-desc">追踪量产节点、融资动向、供应链降本与重要合作。</div></div><div class="bp-card"><div class="bp-num">04</div><div class="bp-title">趋势小结与下周关注</div><div class="bp-desc">归纳 2–4 条值得持续跟踪的技术与研究脉络。</div></div></div></div>`;
  }
  function renderContent() {
    const col = document.getElementById("content-col");
    const filterStrip = document.getElementById("filter-strip");
    const issues = getActiveIssues();
    state.filteredFlat = [];
    if (state.mode === "weekly" && !issues.length) { renderWeeklyPlaceholder(col); return; }
    filterStrip.style.display = "";
    const scoped = state.selectedDate === "all" ? issues : issues.filter(i => i.date === state.selectedDate);
    const q = state.query.trim();
    const parts = [];
    scoped.forEach(iss => {
      const items = (iss.items || []).filter(it => (state.category === "all" || it.category === state.category) && matchesQuery(it, iss, q));
      if (!items.length) return;
      const itemsHtml = items.map(item => {
        const flatIdx = state.filteredFlat.length;
        state.filteredFlat.push({ item, issue: iss });
        const metricsHtml = Array.isArray(item.metrics) && item.metrics.length ? `<div class="metrics-row">${item.metrics.map(m => `<span class="metric-chip">${highlightText(m, q)}</span>`).join("")}</div>` : "";
        const tagsHtml = (Array.isArray(item.tags) ? item.tags : []).map(t => `<span class="tag-item">${highlightText(t, q)}</span>`).join("");
        const m = item.media || {};
        const badges = [];
        if (m.youtube && m.youtube.id) badges.push(`<span class="media-pill video">▶ 视频</span>`);
        if (Array.isArray(m.images) && m.images.length) badges.push(`<span class="media-pill">图 ${m.images.length}</span>`);
        return `<article class="item-card" tabindex="0" role="button" data-idx="${flatIdx}" aria-label="查看详情：${escapeHtml(item.title)}"><div class="item-meta"><span class="cat-badge cat-${escapeHtml(item.category)}">${escapeHtml(CAT_LABELS[item.category] || item.category)}</span><span class="item-date">${escapeHtml(item.date)}</span>${badges.join("")}</div><h3 class="item-title">${highlightText(item.title, q)}</h3><p class="item-summary">${highlightText((item.detail && item.detail.tldr) || item.summary, q)}</p>${metricsHtml}<div class="item-footer"><div class="tag-list">${tagsHtml}</div><span class="read-more-hint">查看完整解读 →</span></div></article>`;
      }).join("");
      parts.push(`<section class="issue-block" id="issue-${escapeHtml(iss.date)}"><header class="issue-header"><div class="issue-kicker"><span>ISSUE ${escapeHtml(iss.issueNo)}</span><span class="dot-sep">·</span><span>${escapeHtml(iss.displayDate)}</span><span class="issue-kicker-muted">(${escapeHtml(iss.weekday)})</span></div><h2 class="issue-headline">${highlightText(iss.headline, q)}</h2><p class="issue-deck">${highlightText(iss.summary, q)}</p></header><div class="items-list">${itemsHtml}</div></section>`);
    });
    const matched = state.filteredFlat.length;
    const statusLine = document.getElementById("status-line");
    if (!matched) {
      statusLine.textContent = "0 条匹配";
      col.innerHTML = `<div class="empty-state"><p class="empty-kicker">No Results</p><h2 class="empty-title">没有找到匹配的资讯条目</h2><p class="empty-desc">尝试换一个关键词，或清空当前的板块与日期筛选条件。</p><button type="button" class="reset-btn" id="reset-filters-btn">重置筛选</button></div>`;
      document.getElementById("reset-filters-btn").addEventListener("click", () => {
        state.category = "all"; state.selectedDate = "all"; state.query = "";
        document.getElementById("search-input").value = ""; document.getElementById("search-clear").classList.remove("visible"); renderAll();
      });
      return;
    }
    statusLine.textContent = q ? `匹配 ${matched} 条（关键词：${q}）` : `显示 ${matched} 条动态`;
    col.innerHTML = parts.join("");
    col.querySelectorAll(".item-card").forEach(card => {
      const idx = parseInt(card.dataset.idx, 10);
      card.addEventListener("click", () => openDrawer(idx));
      card.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openDrawer(idx); } });
    });
  }
  function buildFallbackVisualHtml(item) {
    const rawComp = item.detail && item.detail.comparison;
    const comp = Array.isArray(rawComp) ? rawComp : [];
    const metrics = Array.isArray(item.metrics) ? item.metrics : [];
    const fallbackItems = comp.length
      ? comp.slice(0, 4).map(c => `<div class="fm-card"><div class="fm-val">${escapeHtml(c && typeof c === "object" ? c.value : c)}</div><div class="fm-note">${escapeHtml(c && typeof c === "object" ? (c.label || "关键指标") : "核心指标摘要")}</div></div>`).join("")
      : metrics.map(m => `<div class="fm-card"><div class="fm-val">${escapeHtml(m)}</div><div class="fm-note">核心指标摘要</div></div>`).join("");
    if (!fallbackItems) return "";
    return `<div class="fallback-visual"><div class="fallback-inner"><div class="fallback-label">Key Snapshot · 核心指标速览</div><div class="fallback-metrics">${fallbackItems}</div></div></div>`;
  }
  function renderDrawerContent(entry) {
    const { item, issue } = entry;
    const d = item.detail || {};
    const m = item.media || {};
    const body = document.getElementById("drawer-body");
    let mediaHtml = "";
    if (m.youtube && m.youtube.id) {
      const ytUrl = m.youtube.url || `https://www.youtube.com/watch?v=${m.youtube.id}`;
      const ytThumb = m.youtube.thumbnail || `https://i.ytimg.com/vi/${m.youtube.id}/sddefault.jpg`;
      const ytFallback = m.youtube.fallbackThumb || `https://i.ytimg.com/vi/${m.youtube.id}/hqdefault.jpg`;
      const ytAuthor = m.youtube.author ? ` · ${escapeHtml(m.youtube.author)}` : "";
      const ytTitle = m.youtube.title || item.title;
      mediaHtml += `<a class="video-poster-card" href="${escapeHtml(ytUrl)}" target="_blank" rel="noopener noreferrer" aria-label="在 YouTube 观看：${escapeHtml(ytTitle)}"><img src="${escapeHtml(ytThumb)}" alt="${escapeHtml(ytTitle)}" loading="lazy" onerror="if(!this.dataset.triedFallback){this.dataset.triedFallback='1';this.src='${escapeHtml(ytFallback)}';}else{this.style.display='none';}" /><div class="video-poster-scrim"></div><div class="video-play-btn" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M8 5.14v13.72a1 1 0 0 0 1.5.86l11-6.86a1 1 0 0 0 0-1.72l-11-6.86A1 1 0 0 0 8 5.14z"/></svg></div><div class="video-poster-meta"><div class="video-poster-text"><div class="video-poster-kicker">YOUTUBE 视频${ytAuthor}</div><div class="video-poster-title">${escapeHtml(ytTitle)}</div></div><span class="video-poster-cta">在 YouTube 观看 ↗</span></div></a><div class="media-caption-bar"><span class="video-poster-note">为避免预览沙箱限制（Error 153），点击封面卡将在新标签页播放原视频</span><a href="${escapeHtml(ytUrl)}" target="_blank" rel="noopener noreferrer">在 YouTube 打开 ↗</a></div>`;
    }
    if (Array.isArray(m.images) && m.images.length) {
      mediaHtml += `<div class="img-gallery">${m.images.map(img => `<figure class="img-figure"><img src="${escapeHtml(img.url)}" alt="${escapeHtml(img.caption || item.title)}" loading="lazy" onerror="this.closest('figure').style.display='none';" />${img.caption ? `<figcaption>${escapeHtml(img.caption)}</figcaption>` : ""}</figure>`).join("")}</div>`;
    }
    if (!mediaHtml) mediaHtml = buildFallbackVisualHtml(item);
    const highlightsHtml = Array.isArray(d.highlights) && d.highlights.length ? `<div class="detail-section"><h3 class="detail-heading">核心方法与技术亮点</h3><ul class="detail-list">${d.highlights.map(h => `<li>${escapeHtml(h)}</li>`).join("")}</ul></div>` : "";
    let compHtml = "";
    if (Array.isArray(d.comparison) && d.comparison.length) {
      compHtml = `<div class="detail-section"><h3 class="detail-heading">关键数据与对比结果</h3><table class="comp-table"><thead><tr><th>维度 / 指标</th><th>数值</th><th>对比说明</th></tr></thead><tbody>${d.comparison.map(c => `<tr><td>${escapeHtml(c && typeof c === "object" ? c.label : "对比要点")}</td><td class="comp-val">${escapeHtml(c && typeof c === "object" ? c.value : c)}</td><td>${escapeHtml(c && typeof c === "object" ? (c.note || "—") : "—")}</td></tr>`).join("")}</tbody></table></div>`;
    } else if (typeof d.comparison === "string" && d.comparison.trim()) {
      compHtml = `<div class="detail-section"><h3 class="detail-heading">关键数据与对比结果</h3><p class="detail-p">${escapeHtml(d.comparison)}</p></div>`;
    }
    const sourcesHtml = (Array.isArray(item.sources) ? item.sources : []).filter(s => s && s.url).map(s => `<a class="source-btn" href="${escapeHtml(s.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(s.label)} ↗</a>`).join("");
    body.innerHTML = `<div class="drawer-kicker"><span class="cat-badge cat-${escapeHtml(item.category)}">${escapeHtml(CAT_LABELS[item.category] || item.category)}</span><span class="item-date">${escapeHtml(item.date)}</span><span class="item-date">· 第 ${escapeHtml(issue.issueNo)} 期</span></div><h2 class="drawer-title" id="drawer-title">${escapeHtml(item.title)}</h2><div class="tldr-box"><div class="tldr-label">TL;DR · 一句话白话总结</div><p class="tldr-text">${escapeHtml(d.tldr || item.summary)}</p></div>${mediaHtml ? `<div class="media-stage">${mediaHtml}</div>` : ""}<div class="detail-section"><h3 class="detail-heading">背景与解决什么问题</h3><p class="detail-p">${escapeHtml(d.background || item.summary)}</p></div>${highlightsHtml}${compHtml}${d.takeaway ? `<div class="detail-section"><h3 class="detail-heading">局限性、开源状态与参考意义</h3><p class="detail-p">${escapeHtml(d.takeaway)}</p></div>` : ""}<div class="drawer-sources"><span class="source-label">原文溯源：</span>${sourcesHtml}</div>`;
    body.scrollTop = 0;
  }
  function updateDrawerNav() {
    const total = state.filteredFlat.length;
    document.getElementById("drawer-pos").textContent = `${state.activeIndex + 1} / ${total}`;
    document.getElementById("btn-prev").disabled = state.activeIndex <= 0;
    document.getElementById("btn-next").disabled = state.activeIndex >= total - 1;
  }
  function openDrawer(idx) {
    if (idx < 0 || idx >= state.filteredFlat.length) return;
    state.activeIndex = idx; renderDrawerContent(state.filteredFlat[idx]); updateDrawerNav();
    document.getElementById("drawer-backdrop").classList.add("open");
    document.getElementById("drawer-backdrop").setAttribute("aria-hidden", "false");
    document.getElementById("drawer-panel").classList.add("open");
    document.getElementById("drawer-panel").setAttribute("aria-hidden", "false");
    document.body.classList.add("drawer-open");
  }
  function closeDrawer() {
    document.getElementById("drawer-backdrop").classList.remove("open");
    document.getElementById("drawer-backdrop").setAttribute("aria-hidden", "true");
    document.getElementById("drawer-panel").classList.remove("open");
    document.getElementById("drawer-panel").setAttribute("aria-hidden", "true");
    document.body.classList.remove("drawer-open");
    document.getElementById("drawer-body").innerHTML = "";
    state.activeIndex = -1;
  }
  document.getElementById("drawer-backdrop").addEventListener("click", closeDrawer);
  document.getElementById("btn-close").addEventListener("click", closeDrawer);
  document.getElementById("btn-prev").addEventListener("click", () => { if (state.activeIndex > 0) openDrawer(state.activeIndex - 1); });
  document.getElementById("btn-next").addEventListener("click", () => { if (state.activeIndex < state.filteredFlat.length - 1) openDrawer(state.activeIndex + 1); });
  document.addEventListener("keydown", e => {
    if (state.activeIndex === -1) return;
    if (e.key === "Escape") closeDrawer();
    else if (e.key === "ArrowLeft" && state.activeIndex > 0) openDrawer(state.activeIndex - 1);
    else if (e.key === "ArrowRight" && state.activeIndex < state.filteredFlat.length - 1) openDrawer(state.activeIndex + 1);
  });
  function renderAll() {
    document.querySelectorAll(".mode-tab").forEach(tab => {
      const a = tab.dataset.mode === state.mode;
      tab.classList.toggle("active", a); tab.setAttribute("aria-selected", a ? "true" : "false");
    });
    renderArchiveRail(); renderCategoryPills(); renderContent();
  }
  document.querySelectorAll(".mode-tab").forEach(tab => tab.addEventListener("click", () => {
    if (state.mode === tab.dataset.mode) return;
    state.mode = tab.dataset.mode; state.selectedDate = "all"; state.category = "all"; renderAll();
  }));
  const searchInput = document.getElementById("search-input");
  const searchClear = document.getElementById("search-clear");
  searchInput.addEventListener("input", () => {
    state.query = searchInput.value; searchClear.classList.toggle("visible", state.query.length > 0);
    renderCategoryPills(); renderContent();
  });
  searchClear.addEventListener("click", () => {
    searchInput.value = ""; state.query = ""; searchClear.classList.remove("visible"); searchInput.focus();
    renderCategoryPills(); renderContent();
  });
  updateMasthead(); renderAll();
})();
</script>
</body>
</html>
"""

def main():
    data = json.loads(ARCHIVE_JSON.read_text(encoding="utf-8"))
    safe_json = json.dumps(data, ensure_ascii=False, indent=2).replace("</", "<\\/")
    html = TEMPLATE.replace("__ARCHIVE_JSON__", safe_json)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Built {OUT_HTML} ({len(html)} bytes)")

if __name__ == "__main__":
    main()
