# news-image-20261129 — build notes (working)

- Competition: news-image-20261129 — "Sum up 29 November's world news in one
  image", $100 USDC, program/v1. Entries close 2026-12-01T00:00:00Z (07:00 WIB
  1 Dec). Result due 2026-12-15T08:00:00Z.
- Title: "29 November 2026 — Spain votes, Taiwan's nuclear yes, Hormuz
  tankers hit: 45 stories, 9 regions in one image".
- Repo: https://github.com/mizuseii/news-image-20261129 (public, created
  2026-11-29 after opening 2026-11-29T00:00:00Z).
- Anchor: makefun anchor 4b0f50c39050f5264e29d506d552af5198f25242 round 34372541
  (drand quicknet, fetched live from the public drand API).
- Wallet (owner.json + freshness.json):
  Acnv9WDhgaas7EeLBQm97aMoyUjN3pZsEY92NxJn6oNU
- entry.png: 1024x1024, 469,752 bytes, sha256
  e9cb799bc9d8b6d74ae2a56068e014dc60504e8e62c63a8d40edc4532618de92.
  Deterministic: draw_news.py regenerates identical bytes across runs
  (verified, sha256 match); main.py copies the vendored PNG byte-identical.
- 45 stories, 9 regions, UTC timeline (6 nodes), numbers panel (6),
  sources footer + date check (29 Nov 2026 was a Sunday — verified with
  `date`).
- LEAD: Spain votes in a snap election (38.7m eligible; PP ~31%, PSOE ~29%,
  Vox ~18%). Regions: Europe, Middle East, Asia-Pacific, Americas, Africa,
  Markets & Economy, Science & Health, Sport, Culture & World (5 stories
  each).
- Code written fresh in-session (draw_news.py: 5x7 font + canvas + PNG
  encoder; main.py: copy entrypoint). No file copied from prior days' entries.
- Research: all stories verified from 29 Nov 2026 reporting (Reuters news
  schedule + health summary, BBC/Guardian via search, ANI, WHO, PANA,
  AfricaFrontPage 29 Nov edition). Deliberately NOT pictured as 29 Nov news:
  the Kunar school blast (28 Nov — yesterday's lead), the Davis Cup final
  RESULT (final starts 15:00 CET, after build time — pictured as scheduled),
  the Spain election RESULT (polls close 20:00 CET — pictured as voting day,
  polls only).
