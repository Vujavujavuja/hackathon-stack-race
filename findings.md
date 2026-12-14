# Findings: hackathon tech stacks before and after ChatGPT

All numbers below are generated from `data/hackrace.duckdb` by `python -m hackrace analyze` and re-checked by `python -m hackrace verify`. Nothing in this file is typed by hand.

- **P1 (pre-ChatGPT):** hackathons whose submission period ended 2021-12-01 to 2022-11-30.
- **P2 (latest):** hackathons whose submission period ended 2025-12-01 to 2026-11-30.
- **Share** = % of a window's projects with at least one Built-with tag that use the technology. Ranks are by share within a window. `Change = P1 rank - P2 rank` (positive = gained places).
- **Universe** per cut = union of the top 120 technologies by share in P1 and in P2. NEW = outside the P1 top 120; DROPPED = outside the P2 top 120.

## Data

| | P1 | P2 |
|---|---:|---:|
| Hackathons in the live Devpost listing ending in the window | 1,184 | 2,402 |
| Hackathons with at least one project in the dataset | 894 | 699 |
| Projects (deduplicated on URL) | 31,812 | 2,036 |
| Projects with at least one tag (share denominator) | 31,805 | 2,031 |
| Winning projects with at least one tag | 7,207 | 202 |
| Median raw tags per tagged project | 4.0 | 8.0 |
| Median distinct canonical technologies per tagged project | 4.0 | 8.0 |

Sources: P1 from hf 31,805, P1 from scrape 7, P2 from scrape 2,036.

P1 coverage of the Hugging Face snapshot against the live Devpost listing: 1,015 of 1,184 P1 hackathons are in the HF listing (85.7%), 887 with projects (74.9%). The second figure is under the 80% threshold, so the P1 hackathons missing from HF were scraped.

Gallery pages of scraped hackathons list 145,013 project URLs; their headers state 145,879 submissions. The difference is submissions counted by Devpost but not shown in the public gallery (no page shows a duplicate; some pages show fewer than 24 entries).

Project pages parsed from scraped galleries: 2,043 of 135,467 gallery project URLs (1.5%); not yet fetched: 133,424; gone (404/410): 0. Project pages are crawled in a seeded random order, so a partial crawl is a uniform random sample of gallery projects; 95% confidence intervals are given for headline shares.

## Headline stats

| Cut | Window | Tagged projects | Hackathons | Any LLM/model API | 95% CI | Agent framework | Vector DB | AI coding tool | Generic AI tag | Any of these |
|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| All projects | P1 | 31,805 | 894 | 3.1% | 3.0 to 3.4 | 0.0% | 0.0% | 0.0% | 3.5% | 6.3% |
| All projects | P2 | 2,031 | 699 | 48.4% | 46.2 to 50.6 | 11.5% | 1.7% | 10.8% | 14.6% | 61.1% |
| Winners only | P1 | 7,207 | 791 | 4.8% | 4.3 to 5.3 | 0.0% | 0.0% | 0.1% | 4.4% | 8.6% |
| Winners only | P2 | 202 | 167 | 52.5% | 45.6 to 59.2 | 4.5% | 2.0% | 7.9% | 12.9% | 61.4% |
| AI-mentioning hackathons excluded | P1 | 27,521 | 756 | 2.5% | 2.3 to 2.7 | 0.0% | 0.0% | 0.0% | 3.0% | 5.1% |
| AI-mentioning hackathons excluded | P2 | 523 | 276 | 35.8% | 31.8 to 40.0 | 2.7% | 1.1% | 7.7% | 9.2% | 45.7% |

LLM/model API = any technology in the `LLM/model API` category of `aliases.yaml` (OpenAI, Gemini, Claude, Llama, Groq, Hugging Face, ElevenLabs, Whisper and others). AI coding tool = Cursor, Claude Code, GitHub Copilot, Windsurf, Lovable, Bolt.new, v0, Kiro and similar. Generic AI tag = tags such as `ai`, `llm`, `genai`, `machine-learning`, `rag`.

## All projects

Universe: 182 technologies; 62 NEW, 62 DROPPED. Full table: `data/rankings_all.csv`.

### P2 top 10

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Python | 2 | 1 | +1 | 31.08% | 39.78% |
| React | 5 | 2 | +3 | 19.94% | 35.45% |
| TypeScript | 11 | 3 | +8 | 5.62% | 35.06% |
| JavaScript | 1 | 4 | -3 | 31.47% | 27.18% |
| Gemini | 3492 | 5 | +3487 | 0.00% | 23.58% |
| CSS | 4 | 6 | -2 | 24.06% | 21.91% |
| HTML | 3 | 7 | -4 | 26.09% | 20.43% |
| Node.js | 6 | 8 | -2 | 11.26% | 19.01% |
| Tailwind CSS | 25 | 9 | +16 | 2.65% | 18.46% |
| Next.js | 16 | 10 | +6 | 4.09% | 16.69% |

### Top 10 risers (in both top-120 lists)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| OpenAI | 92 | 13 | +79 | 0.70% | 10.68% |
| FastAPI | 87 | 11 | +76 | 0.73% | 15.85% |
| Three.js | 113 | 40 | +73 | 0.48% | 3.50% |
| AI (generic tag) | 88 | 18 | +70 | 0.72% | 8.71% |
| REST API | 94 | 25 | +69 | 0.66% | 5.66% |
| Expo | 106 | 49 | +57 | 0.58% | 2.95% |
| Vercel | 70 | 16 | +54 | 0.99% | 9.50% |
| Firestore | 103 | 54 | +49 | 0.59% | 2.56% |
| SQLite | 62 | 22 | +40 | 1.12% | 6.70% |
| Docker | 55 | 19 | +36 | 1.29% | 7.78% |

### Top 10 fallers (in both top-120 lists)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Dart | 33 | 111 | -78 | 1.96% | 0.98% |
| Java | 13 | 88 | -75 | 4.87% | 1.43% |
| Rust | 39 | 113 | -74 | 1.78% | 0.98% |
| Google Maps | 40 | 108 | -68 | 1.75% | 1.03% |
| C# | 24 | 85 | -61 | 2.72% | 1.53% |
| Unity | 26 | 83 | -57 | 2.60% | 1.58% |
| SQL | 52 | 109 | -57 | 1.36% | 1.03% |
| Flutter | 18 | 72 | -54 | 3.64% | 1.72% |
| Go | 65 | 118 | -53 | 1.06% | 0.94% |
| Figma | 8 | 60 | -52 | 7.49% | 2.26% |

### NEW entries (in the P2 top 120, not in the P1 top 120)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Gemini | 3492 | 5 | NEW | 0.00% | 23.58% |
| Vite | 160 | 12 | NEW | 0.30% | 14.38% |
| Claude | - | 17 | NEW | 0.00% | 9.45% |
| Supabase | 227 | 20 | NEW | 0.18% | 7.43% |
| OpenAI Codex | 1059 | 23 | NEW | 0.02% | 6.60% |
| MCP | - | 26 | NEW | 0.00% | 5.56% |
| Vitest | 3503 | 28 | NEW | 0.00% | 4.63% |
| Render | 669 | 31 | NEW | 0.03% | 3.99% |
| ElevenLabs | - | 32 | NEW | 0.00% | 3.89% |
| Zod | 2287 | 34 | NEW | 0.01% | 3.74% |
| AI agents (tag) | - | 35 | NEW | 0.00% | 3.69% |
| Playwright | 2286 | 36 | NEW | 0.01% | 3.69% |
| Pydantic | 3499 | 41 | NEW | 0.00% | 3.40% |
| Pytest | 3500 | 42 | NEW | 0.00% | 3.25% |
| Uvicorn | 787 | 45 | NEW | 0.03% | 3.10% |
| Groq | 3494 | 47 | NEW | 0.00% | 3.00% |
| WebSockets | 176 | 48 | NEW | 0.28% | 3.00% |
| PayPal | 726 | 50 | NEW | 0.03% | 2.95% |
| Google Cloud Run | 455 | 51 | NEW | 0.06% | 2.90% |
| Framer Motion | 330 | 52 | NEW | 0.10% | 2.86% |
| Cloudflare | 192 | 53 | NEW | 0.23% | 2.81% |
| RevenueCat | - | 55 | NEW | 0.00% | 2.56% |
| LLM (generic tag) | 3495 | 59 | NEW | 0.00% | 2.31% |
| Vertex AI | 1061 | 65 | NEW | 0.02% | 2.02% |
| Redis | 139 | 67 | NEW | 0.36% | 1.87% |
| Google ADK | - | 68 | NEW | 0.00% | 1.82% |
| Lucide | - | 69 | NEW | 0.00% | 1.82% |
| OpenStreetMap | 282 | 70 | NEW | 0.13% | 1.82% |
| SwiftUI | 147 | 71 | NEW | 0.35% | 1.77% |
| Web (tag) | 166 | 74 | NEW | 0.30% | 1.72% |
| Zustand | 1062 | 75 | NEW | 0.02% | 1.72% |
| SQLAlchemy | 164 | 77 | NEW | 0.30% | 1.67% |
| Leaflet | 194 | 80 | NEW | 0.23% | 1.62% |
| NVIDIA NIM | - | 81 | NEW | 0.00% | 1.62% |
| MediaPipe | 121 | 82 | NEW | 0.44% | 1.58% |
| Amazon Bedrock | - | 84 | NEW | 0.00% | 1.53% |
| shadcn/ui | - | 86 | NEW | 0.00% | 1.53% |
| GitHub Actions | 390 | 87 | NEW | 0.07% | 1.48% |
| Railway | 561 | 90 | NEW | 0.04% | 1.43% |
| Recharts | 668 | 91 | NEW | 0.03% | 1.43% |
| npm | 141 | 92 | NEW | 0.36% | 1.38% |
| Nebius AI | - | 93 | NEW | 0.00% | 1.33% |
| Cloud (tag) | 129 | 94 | NEW | 0.40% | 1.28% |
| Claude Code | - | 95 | NEW | 0.00% | 1.23% |
| Prisma | 155 | 96 | NEW | 0.32% | 1.23% |
| Web Speech API | 302 | 97 | NEW | 0.12% | 1.23% |
| AG Grid | - | 98 | NEW | 0.00% | 1.18% |
| JWT | 235 | 99 | NEW | 0.16% | 1.18% |
| OpenRouter | - | 100 | NEW | 0.00% | 1.18% |
| RAG (tag) | - | 101 | NEW | 0.00% | 1.18% |
| Pillow | 196 | 102 | NEW | 0.22% | 1.13% |
| ESP32 | 174 | 103 | NEW | 0.28% | 1.08% |
| Ollama | - | 104 | NEW | 0.00% | 1.08% |
| Whisper | 727 | 105 | NEW | 0.03% | 1.08% |
| AWS Lambda | 171 | 106 | NEW | 0.29% | 1.03% |
| Computer vision (tag) | 186 | 110 | NEW | 0.25% | 0.98% |
| FFmpeg | 405 | 112 | NEW | 0.07% | 0.98% |
| Strands Agents | - | 114 | NEW | 0.00% | 0.98% |
| Devvit (Reddit) | - | 116 | NEW | 0.00% | 0.94% |
| Firebase AI Logic | - | 117 | NEW | 0.00% | 0.94% |
| Google Antigravity | - | 119 | NEW | 0.00% | 0.94% |
| Hono | - | 120 | NEW | 0.00% | 0.94% |

### DROPPED (in the P1 top 120, not in the P2 top 120)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Solidity | 7 | 210 | DROPPED | 7.95% | 0.49% |
| Bootstrap | 15 | 365 | DROPPED | 4.34% | 0.25% |
| Twilio | 19 | 135 | DROPPED | 2.92% | 0.84% |
| TensorFlow | 22 | 170 | DROPPED | 2.83% | 0.59% |
| IPFS | 27 | 1286 | DROPPED | 2.60% | 0.05% |
| Django | 30 | 439 | DROPPED | 2.18% | 0.20% |
| Hardhat | 32 | 560 | DROPPED | 1.97% | 0.15% |
| Android Studio | 36 | 436 | DROPPED | 1.84% | 0.20% |
| MySQL | 37 | 189 | DROPPED | 1.84% | 0.54% |
| Heroku | 38 | - | DROPPED | 1.79% | 0.00% |
| Polygon | 45 | 567 | DROPPED | 1.58% | 0.15% |
| Replit | 46 | 224 | DROPPED | 1.53% | 0.44% |
| Chainlink | 47 | - | DROPPED | 1.49% | 0.00% |
| PHP | 48 | 277 | DROPPED | 1.44% | 0.34% |
| Vue.js | 49 | 279 | DROPPED | 1.41% | 0.34% |
| Azure | 53 | 238 | DROPPED | 1.36% | 0.39% |
| ethers.js | 54 | 629 | DROPPED | 1.29% | 0.15% |
| Blockchain (tag) | 57 | 271 | DROPPED | 1.24% | 0.34% |
| Canva | 58 | 182 | DROPPED | 1.23% | 0.54% |
| Visual Studio | 60 | 575 | DROPPED | 1.22% | 0.15% |
| Web3 (tag) | 61 | 1304 | DROPPED | 1.13% | 0.05% |
| Pygame | 66 | 318 | DROPPED | 1.04% | 0.30% |
| jQuery | 67 | - | DROPPED | 1.02% | 0.00% |
| NLP (tag) | 68 | 133 | DROPPED | 1.02% | 0.84% |
| Material UI | 69 | 564 | DROPPED | 1.01% | 0.15% |
| NEAR | 71 | - | DROPPED | 0.93% | 0.00% |
| Angular | 72 | 787 | DROPPED | 0.91% | 0.10% |
| Adobe Photoshop | 73 | 786 | DROPPED | 0.90% | 0.10% |
| Discord | 74 | 553 | DROPPED | 0.90% | 0.15% |
| Jupyter | 77 | 562 | DROPPED | 0.85% | 0.15% |
| Keras | 79 | 796 | DROPPED | 0.84% | 0.10% |
| Moralis | 80 | - | DROPPED | 0.83% | 0.00% |
| CockroachDB | 81 | 272 | DROPPED | 0.83% | 0.34% |
| Wix | 82 | - | DROPPED | 0.81% | 0.00% |
| Lens Studio | 83 | 442 | DROPPED | 0.77% | 0.20% |
| Sass | 84 | 1298 | DROPPED | 0.76% | 0.05% |
| C | 85 | 219 | DROPPED | 0.75% | 0.44% |
| Tkinter | 86 | 450 | DROPPED | 0.74% | 0.20% |
| MetaMask | 89 | 799 | DROPPED | 0.71% | 0.10% |
| Cohere | 90 | - | DROPPED | 0.71% | 0.00% |
| Socket.IO | 91 | 246 | DROPPED | 0.70% | 0.39% |
| Matplotlib | 95 | 146 | DROPPED | 0.66% | 0.74% |
| GraphQL | 96 | 795 | DROPPED | 0.64% | 0.10% |
| Raspberry Pi | 97 | 157 | DROPPED | 0.64% | 0.69% |
| Ethereum | 98 | 554 | DROPPED | 0.63% | 0.15% |
| Adobe Illustrator | 99 | 785 | DROPPED | 0.62% | 0.10% |
| Truffle | 100 | - | DROPPED | 0.61% | 0.00% |
| Netlify | 101 | 169 | DROPPED | 0.60% | 0.59% |
| Beautiful Soup | 102 | 790 | DROPPED | 0.60% | 0.10% |
| Filecoin | 104 | - | DROPPED | 0.58% | 0.00% |
| Chakra UI | 105 | - | DROPPED | 0.58% | 0.00% |
| XML | 107 | 805 | DROPPED | 0.58% | 0.10% |
| Xcode | 108 | 164 | DROPPED | 0.57% | 0.64% |
| Axios | 109 | 201 | DROPPED | 0.54% | 0.49% |
| Motoko | 110 | - | DROPPED | 0.51% | 0.00% |
| Velo by Wix | 112 | - | DROPPED | 0.48% | 0.00% |
| Google Colab | 114 | 558 | DROPPED | 0.47% | 0.15% |
| Alchemy | 115 | - | DROPPED | 0.47% | 0.00% |
| Mongoose | 117 | 243 | DROPPED | 0.46% | 0.39% |
| AssemblyAI | 118 | 1272 | DROPPED | 0.46% | 0.05% |
| Domain.com | 119 | - | DROPPED | 0.45% | 0.00% |
| Twitter / X API | 120 | - | DROPPED | 0.45% | 0.00% |

## Winners only

Universe: 188 technologies; 68 NEW, 68 DROPPED. Full table: `data/rankings_winners.csv`.

### P2 top 10

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Python | 2 | 1 | +1 | 31.71% | 42.57% |
| React | 5 | 2 | +3 | 25.39% | 38.61% |
| JavaScript | 1 | 3 | -2 | 34.91% | 36.14% |
| TypeScript | 11 | 4 | +7 | 7.92% | 35.64% |
| Gemini | 1495 | 5 | +1490 | 0.01% | 30.20% |
| CSS | 4 | 6 | -2 | 25.84% | 25.74% |
| HTML | 3 | 7 | -4 | 27.72% | 22.28% |
| Tailwind CSS | 19 | 8 | +11 | 4.05% | 21.29% |
| Next.js | 14 | 9 | +5 | 5.80% | 20.79% |
| Node.js | 6 | 10 | -4 | 14.11% | 19.80% |

### Top 10 risers (in both top-120 lists)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Three.js | 101 | 21 | +80 | 0.82% | 6.44% |
| REST API | 113 | 34 | +79 | 0.67% | 4.46% |
| Expo | 115 | 38 | +77 | 0.62% | 3.96% |
| FastAPI | 81 | 12 | +69 | 1.08% | 15.35% |
| AI (generic tag) | 90 | 24 | +66 | 0.94% | 5.45% |
| OpenAI | 79 | 20 | +59 | 1.12% | 6.44% |
| MediaPipe | 103 | 45 | +58 | 0.78% | 3.47% |
| Vercel | 60 | 16 | +44 | 1.43% | 9.90% |
| SQLite | 65 | 23 | +42 | 1.37% | 5.94% |
| Firestore | 97 | 70 | +27 | 0.87% | 1.98% |

### Top 10 fallers (in both top-120 lists)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Figma | 7 | 110 | -103 | 9.56% | 0.99% |
| AWS | 24 | 66 | -42 | 3.39% | 1.98% |
| C# | 25 | 67 | -42 | 3.29% | 1.98% |
| Google Maps | 34 | 71 | -37 | 2.43% | 1.98% |
| Flask | 9 | 43 | -34 | 8.92% | 3.47% |
| Firebase | 10 | 42 | -32 | 8.13% | 3.47% |
| Unity | 26 | 51 | -25 | 3.23% | 2.97% |
| SQL | 56 | 77 | -21 | 1.50% | 1.98% |
| pandas | 36 | 53 | -17 | 2.36% | 2.97% |
| Machine learning (tag) | 31 | 44 | -13 | 2.62% | 3.47% |

### NEW entries (in the P2 top 120, not in the P1 top 120)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Gemini | 1495 | 5 | NEW | 0.01% | 30.20% |
| Vite | 146 | 11 | NEW | 0.46% | 16.34% |
| Claude | - | 13 | NEW | 0.00% | 10.40% |
| ElevenLabs | - | 14 | NEW | 0.00% | 9.90% |
| Supabase | 213 | 18 | NEW | 0.26% | 6.93% |
| WebSockets | 155 | 28 | NEW | 0.42% | 4.95% |
| ESP32 | 148 | 30 | NEW | 0.44% | 4.46% |
| Groq | - | 31 | NEW | 0.00% | 4.46% |
| Uvicorn | 1502 | 35 | NEW | 0.01% | 4.46% |
| OpenStreetMap | 224 | 40 | NEW | 0.25% | 3.96% |
| Pydantic | 1498 | 41 | NEW | 0.01% | 3.96% |
| AI agents (tag) | - | 49 | NEW | 0.00% | 2.97% |
| Leaflet | 186 | 50 | NEW | 0.32% | 2.97% |
| Vitest | 1503 | 52 | NEW | 0.01% | 2.97% |
| shadcn/ui | - | 54 | NEW | 0.00% | 2.97% |
| Cloudflare | 147 | 56 | NEW | 0.44% | 2.48% |
| Framer Motion | 296 | 57 | NEW | 0.15% | 2.48% |
| Pytest | 1499 | 58 | NEW | 0.01% | 2.48% |
| RAG (tag) | - | 59 | NEW | 0.00% | 2.48% |
| Solana | 176 | 61 | NEW | 0.36% | 2.48% |
| Whisper | 418 | 62 | NEW | 0.08% | 2.48% |
| Zod | - | 63 | NEW | 0.00% | 2.48% |
| tiger-data | - | 64 | NEW | 0.00% | 2.48% |
| xAI Grok | - | 65 | NEW | 0.00% | 2.48% |
| Claude Code | - | 68 | NEW | 0.00% | 1.98% |
| Fastify | 310 | 69 | NEW | 0.14% | 1.98% |
| LLM (generic tag) | - | 72 | NEW | 0.00% | 1.98% |
| Lovable | - | 73 | NEW | 0.00% | 1.98% |
| Ollama | - | 75 | NEW | 0.00% | 1.98% |
| Railway | 415 | 76 | NEW | 0.08% | 1.98% |
| YOLO | 316 | 80 | NEW | 0.14% | 1.98% |
| gsap | 813 | 81 | NEW | 0.04% | 1.98% |
| ESLint | 411 | 83 | NEW | 0.08% | 1.49% |
| Google Antigravity | - | 85 | NEW | 0.00% | 1.49% |
| Hugging Face | 233 | 86 | NEW | 0.24% | 1.49% |
| Llama | - | 87 | NEW | 0.00% | 1.49% |
| MapLibre | - | 88 | NEW | 0.00% | 1.49% |
| Pillow | 188 | 89 | NEW | 0.31% | 1.49% |
| Render | 966 | 90 | NEW | 0.03% | 1.49% |
| SQLAlchemy | 153 | 91 | NEW | 0.42% | 1.49% |
| Snowflake | - | 92 | NEW | 0.00% | 1.49% |
| Transformers (HF library) | 267 | 93 | NEW | 0.19% | 1.49% |
| Zustand | 573 | 94 | NEW | 0.06% | 1.49% |
| lerobot | - | 95 | NEW | 0.00% | 1.49% |
| livekit | - | 96 | NEW | 0.00% | 1.49% |
| localstorage | 633 | 97 | NEW | 0.06% | 1.49% |
| tailscale | 4059 | 98 | NEW | 0.01% | 1.49% |
| vultr | 4340 | 99 | NEW | 0.01% | 1.49% |
| Amazon Bedrock | - | 100 | NEW | 0.00% | 0.99% |
| Bash | 139 | 101 | NEW | 0.47% | 0.99% |
| Chart.js | 151 | 102 | NEW | 0.42% | 0.99% |
| Chrome | 140 | 103 | NEW | 0.47% | 0.99% |
| Clerk | - | 104 | NEW | 0.00% | 0.99% |
| Cursor | - | 105 | NEW | 0.00% | 0.99% |
| DeepSeek | - | 106 | NEW | 0.00% | 0.99% |
| Deepgram | 568 | 107 | NEW | 0.06% | 0.99% |
| DynamoDB | 182 | 108 | NEW | 0.33% | 0.99% |
| FFmpeg | 341 | 109 | NEW | 0.11% | 0.99% |
| Framer | 412 | 111 | NEW | 0.08% | 0.99% |
| Gemma | - | 112 | NEW | 0.00% | 0.99% |
| GitHub Actions | 289 | 113 | NEW | 0.17% | 0.99% |
| Google Places | 209 | 114 | NEW | 0.26% | 0.99% |
| JSX | 248 | 115 | NEW | 0.21% | 0.99% |
| Kaggle | 173 | 116 | NEW | 0.36% | 0.99% |
| LangGraph | - | 117 | NEW | 0.00% | 0.99% |
| Lucide | - | 118 | NEW | 0.00% | 0.99% |
| MCP | - | 119 | NEW | 0.00% | 0.99% |
| Meta Quest | 298 | 120 | NEW | 0.15% | 0.99% |

### DROPPED (in the P1 top 120, not in the P2 top 120)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Solidity | 8 | - | DROPPED | 9.41% | 0.00% |
| Twilio | 15 | 235 | DROPPED | 5.80% | 0.49% |
| Google Cloud | 16 | 200 | DROPPED | 5.36% | 0.49% |
| Bootstrap | 17 | 184 | DROPPED | 4.90% | 0.49% |
| IPFS | 20 | - | DROPPED | 3.91% | 0.00% |
| Java | 21 | 204 | DROPPED | 3.90% | 0.49% |
| TensorFlow | 22 | 133 | DROPPED | 3.66% | 0.99% |
| Flutter | 23 | 195 | DROPPED | 3.40% | 0.49% |
| Django | 30 | - | DROPPED | 2.73% | 0.00% |
| Hardhat | 33 | - | DROPPED | 2.50% | 0.00% |
| Heroku | 37 | - | DROPPED | 2.34% | 0.00% |
| Rust | 38 | 227 | DROPPED | 2.32% | 0.49% |
| Polygon | 40 | - | DROPPED | 2.25% | 0.00% |
| Chainlink | 42 | - | DROPPED | 2.16% | 0.00% |
| Azure | 44 | - | DROPPED | 1.83% | 0.00% |
| ethers.js | 45 | - | DROPPED | 1.83% | 0.00% |
| Swift | 46 | 132 | DROPPED | 1.80% | 0.99% |
| Dart | 47 | - | DROPPED | 1.79% | 0.00% |
| MySQL | 48 | - | DROPPED | 1.79% | 0.00% |
| Vue.js | 49 | 134 | DROPPED | 1.73% | 0.99% |
| Android Studio | 52 | - | DROPPED | 1.71% | 0.00% |
| jQuery | 54 | - | DROPPED | 1.60% | 0.00% |
| CockroachDB | 57 | - | DROPPED | 1.47% | 0.00% |
| Web3 (tag) | 58 | - | DROPPED | 1.44% | 0.00% |
| Blockchain (tag) | 59 | 183 | DROPPED | 1.43% | 0.49% |
| Go | 61 | 198 | DROPPED | 1.39% | 0.49% |
| Replit | 62 | 128 | DROPPED | 1.39% | 0.99% |
| Wix | 67 | - | DROPPED | 1.36% | 0.00% |
| Material UI | 69 | - | DROPPED | 1.30% | 0.00% |
| Visual Studio | 70 | 236 | DROPPED | 1.23% | 0.49% |
| Adobe Photoshop | 72 | - | DROPPED | 1.19% | 0.00% |
| Angular | 73 | - | DROPPED | 1.17% | 0.00% |
| DeSo | 74 | - | DROPPED | 1.17% | 0.00% |
| Pygame | 75 | 225 | DROPPED | 1.15% | 0.49% |
| Domain.com | 76 | - | DROPPED | 1.14% | 0.00% |
| Moralis | 77 | - | DROPPED | 1.14% | 0.00% |
| Blender | 78 | 182 | DROPPED | 1.12% | 0.49% |
| PHP | 80 | 222 | DROPPED | 1.10% | 0.49% |
| Android | 82 | 181 | DROPPED | 1.07% | 0.49% |
| Keras | 84 | 206 | DROPPED | 1.05% | 0.49% |
| Sass | 85 | - | DROPPED | 1.05% | 0.00% |
| NEAR | 86 | - | DROPPED | 1.04% | 0.00% |
| Velo by Wix | 87 | - | DROPPED | 0.99% | 0.00% |
| Filecoin | 88 | - | DROPPED | 0.97% | 0.00% |
| Chakra UI | 89 | - | DROPPED | 0.96% | 0.00% |
| Jupyter | 91 | 205 | DROPPED | 0.94% | 0.49% |
| MetaMask | 92 | - | DROPPED | 0.94% | 0.00% |
| Cohere | 93 | - | DROPPED | 0.92% | 0.00% |
| Matplotlib | 94 | 215 | DROPPED | 0.92% | 0.49% |
| Netlify | 95 | 218 | DROPPED | 0.89% | 0.49% |
| Discord | 98 | - | DROPPED | 0.85% | 0.00% |
| C | 99 | 186 | DROPPED | 0.83% | 0.49% |
| Adobe Illustrator | 102 | - | DROPPED | 0.78% | 0.00% |
| web3.storage | 104 | - | DROPPED | 0.78% | 0.00% |
| GraphQL | 105 | - | DROPPED | 0.75% | 0.00% |
| Ethereum | 106 | - | DROPPED | 0.71% | 0.00% |
| Tkinter | 107 | - | DROPPED | 0.71% | 0.00% |
| Xcode | 108 | - | DROPPED | 0.71% | 0.00% |
| Hedera | 109 | - | DROPPED | 0.69% | 0.00% |
| Beautiful Soup | 110 | - | DROPPED | 0.68% | 0.00% |
| Truffle | 111 | - | DROPPED | 0.68% | 0.00% |
| Axios | 112 | - | DROPPED | 0.67% | 0.00% |
| AssemblyAI | 114 | - | DROPPED | 0.65% | 0.00% |
| Mongoose | 116 | - | DROPPED | 0.62% | 0.00% |
| Redux | 117 | - | DROPPED | 0.62% | 0.00% |
| iOS | 118 | - | DROPPED | 0.62% | 0.00% |
| OpenZeppelin | 119 | - | DROPPED | 0.61% | 0.00% |
| SwiftUI | 120 | - | DROPPED | 0.61% | 0.00% |

## AI-mentioning hackathons excluded

Universe: 184 technologies; 64 NEW, 64 DROPPED. Full table: `data/rankings_no_ai_sponsor.csv`.

### P2 top 10

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| React | 5 | 1 | +4 | 20.70% | 34.61% |
| Python | 2 | 2 | +0 | 28.49% | 33.46% |
| TypeScript | 11 | 3 | +8 | 5.92% | 31.55% |
| JavaScript | 1 | 4 | -3 | 32.31% | 30.02% |
| HTML | 3 | 5 | -2 | 26.19% | 25.43% |
| CSS | 4 | 6 | -2 | 24.15% | 25.24% |
| Gemini | 3090 | 7 | +3083 | 0.00% | 18.74% |
| Tailwind CSS | 25 | 8 | +17 | 2.75% | 18.36% |
| Node.js | 6 | 9 | -3 | 11.39% | 17.78% |
| Next.js | 15 | 10 | +5 | 4.37% | 15.68% |

### Top 10 risers (in both top-120 lists)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| AI (generic tag) | 103 | 20 | +83 | 0.58% | 6.69% |
| Three.js | 112 | 34 | +78 | 0.52% | 3.44% |
| FastAPI | 90 | 13 | +77 | 0.67% | 10.71% |
| OpenAI | 94 | 18 | +76 | 0.62% | 7.46% |
| Expo | 104 | 36 | +68 | 0.57% | 3.06% |
| REST API | 86 | 22 | +64 | 0.70% | 5.74% |
| Vercel | 66 | 16 | +50 | 1.07% | 9.18% |
| Streamlit | 95 | 52 | +43 | 0.62% | 2.49% |
| Docker | 58 | 23 | +35 | 1.25% | 5.16% |
| SQLite | 63 | 29 | +34 | 1.09% | 3.82% |

### Top 10 fallers (in both top-120 lists)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Rust | 31 | 114 | -83 | 2.03% | 0.96% |
| TensorFlow | 33 | 116 | -83 | 2.01% | 0.96% |
| Java | 13 | 71 | -58 | 4.88% | 1.72% |
| Dart | 32 | 79 | -47 | 2.01% | 1.53% |
| Machine learning (tag) | 37 | 80 | -43 | 1.82% | 1.53% |
| Firebase | 10 | 49 | -39 | 6.22% | 2.49% |
| Unity | 24 | 59 | -35 | 2.79% | 2.10% |
| Canva | 53 | 86 | -33 | 1.28% | 1.34% |
| Flutter | 18 | 50 | -32 | 3.68% | 2.49% |
| Flask | 9 | 37 | -28 | 6.39% | 3.06% |

### NEW entries (in the P2 top 120, not in the P1 top 120)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Gemini | 3090 | 7 | NEW | 0.00% | 18.74% |
| Vite | 151 | 11 | NEW | 0.34% | 15.68% |
| Claude | - | 15 | NEW | 0.00% | 9.37% |
| Supabase | 208 | 17 | NEW | 0.20% | 8.60% |
| ElevenLabs | - | 24 | NEW | 0.00% | 5.16% |
| Devvit (Reddit) | - | 30 | NEW | 0.00% | 3.63% |
| Redis | 135 | 33 | NEW | 0.38% | 3.44% |
| OpenStreetMap | 257 | 38 | NEW | 0.14% | 3.06% |
| Vitest | 3098 | 40 | NEW | 0.00% | 3.06% |
| WebSockets | 175 | 41 | NEW | 0.26% | 3.06% |
| Zod | 3099 | 42 | NEW | 0.00% | 3.06% |
| Framer Motion | 322 | 46 | NEW | 0.11% | 2.68% |
| Lucide | - | 47 | NEW | 0.00% | 2.68% |
| Hono | - | 51 | NEW | 0.00% | 2.49% |
| OpenAI Codex | 1548 | 54 | NEW | 0.01% | 2.29% |
| Groq | - | 55 | NEW | 0.00% | 2.10% |
| JWT | 229 | 56 | NEW | 0.17% | 2.10% |
| Pydantic | - | 57 | NEW | 0.00% | 2.10% |
| Recharts | 643 | 58 | NEW | 0.04% | 2.10% |
| Zustand | 1077 | 60 | NEW | 0.02% | 2.10% |
| Leaflet | 194 | 61 | NEW | 0.22% | 1.91% |
| Phaser | 234 | 63 | NEW | 0.17% | 1.91% |
| SQLAlchemy | 167 | 66 | NEW | 0.29% | 1.91% |
| Uvicorn | 940 | 67 | NEW | 0.02% | 1.91% |
| Web (tag) | 164 | 68 | NEW | 0.29% | 1.91% |
| reddit | 902 | 69 | NEW | 0.03% | 1.91% |
| shadcn/ui | - | 70 | NEW | 0.00% | 1.91% |
| LLM (generic tag) | 3092 | 72 | NEW | 0.00% | 1.72% |
| Railway | 571 | 73 | NEW | 0.04% | 1.72% |
| gsap | 718 | 75 | NEW | 0.03% | 1.72% |
| npm | 139 | 76 | NEW | 0.36% | 1.72% |
| Cursor | - | 78 | NEW | 0.00% | 1.53% |
| MapLibre | 3093 | 81 | NEW | 0.00% | 1.53% |
| MediaPipe | 132 | 82 | NEW | 0.39% | 1.53% |
| react-router | 355 | 83 | NEW | 0.09% | 1.53% |
| xAI Grok | - | 85 | NEW | 0.00% | 1.53% |
| Cloudflare | 178 | 87 | NEW | 0.25% | 1.34% |
| ESP32 | 165 | 88 | NEW | 0.29% | 1.34% |
| Render | 644 | 89 | NEW | 0.04% | 1.34% |
| RevenueCat | - | 90 | NEW | 0.00% | 1.34% |
| Solana | 146 | 91 | NEW | 0.35% | 1.34% |
| Whisper | 755 | 92 | NEW | 0.03% | 1.34% |
| figmamake | - | 93 | NEW | 0.00% | 1.34% |
| pnpm | 1879 | 94 | NEW | 0.01% | 1.34% |
| tiger-data | - | 95 | NEW | 0.00% | 1.34% |
| Auth0 | 142 | 96 | NEW | 0.36% | 1.15% |
| Claude Code | - | 97 | NEW | 0.00% | 1.15% |
| Electron | 291 | 98 | NEW | 0.12% | 1.15% |
| Lovable | - | 99 | NEW | 0.00% | 1.15% |
| Playwright | 2025 | 100 | NEW | 0.01% | 1.15% |
| Plotly | 188 | 101 | NEW | 0.23% | 1.15% |
| Prisma | 155 | 102 | NEW | 0.33% | 1.15% |
| Spring Boot | 130 | 104 | NEW | 0.40% | 1.15% |
| WebGL | 218 | 105 | NEW | 0.19% | 1.15% |
| compact | - | 106 | NEW | 0.00% | 1.15% |
| midnight | - | 107 | NEW | 0.00% | 1.15% |
| Drizzle ORM | 3088 | 109 | NEW | 0.00% | 0.96% |
| Godot | 198 | 110 | NEW | 0.21% | 0.96% |
| Ollama | - | 112 | NEW | 0.00% | 0.96% |
| PostCSS | 823 | 113 | NEW | 0.03% | 0.96% |
| SwiftUI | 141 | 115 | NEW | 0.36% | 0.96% |
| authentication | 1286 | 117 | NEW | 0.01% | 0.96% |
| localstorage | 785 | 119 | NEW | 0.03% | 0.96% |
| sdk | 415 | 120 | NEW | 0.07% | 0.96% |

### DROPPED (in the P1 top 120, not in the P2 top 120)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Solidity | 7 | - | DROPPED | 9.01% | 0.00% |
| Bootstrap | 16 | 204 | DROPPED | 4.28% | 0.38% |
| Google Cloud | 19 | 128 | DROPPED | 2.94% | 0.76% |
| IPFS | 20 | - | DROPPED | 2.94% | 0.00% |
| Twilio | 21 | 137 | DROPPED | 2.91% | 0.76% |
| Hardhat | 29 | - | DROPPED | 2.22% | 0.00% |
| Django | 30 | 208 | DROPPED | 2.09% | 0.38% |
| MySQL | 34 | 165 | DROPPED | 1.87% | 0.57% |
| Google Maps | 35 | 129 | DROPPED | 1.85% | 0.76% |
| Android Studio | 36 | 200 | DROPPED | 1.83% | 0.38% |
| Polygon | 38 | 367 | DROPPED | 1.77% | 0.19% |
| Heroku | 39 | - | DROPPED | 1.76% | 0.00% |
| Chainlink | 40 | - | DROPPED | 1.71% | 0.00% |
| Replit | 45 | 372 | DROPPED | 1.52% | 0.19% |
| Vue.js | 46 | 386 | DROPPED | 1.50% | 0.19% |
| ethers.js | 48 | - | DROPPED | 1.46% | 0.00% |
| PHP | 50 | 366 | DROPPED | 1.35% | 0.19% |
| Blockchain (tag) | 51 | 147 | DROPPED | 1.34% | 0.57% |
| Web3 (tag) | 56 | - | DROPPED | 1.27% | 0.00% |
| Visual Studio | 59 | 385 | DROPPED | 1.22% | 0.19% |
| Azure | 60 | 202 | DROPPED | 1.13% | 0.38% |
| Android | 61 | 146 | DROPPED | 1.11% | 0.57% |
| Go | 62 | 157 | DROPPED | 1.10% | 0.57% |
| NEAR | 64 | - | DROPPED | 1.08% | 0.00% |
| Pygame | 65 | 135 | DROPPED | 1.08% | 0.76% |
| jQuery | 67 | - | DROPPED | 1.03% | 0.00% |
| Material UI | 68 | 163 | DROPPED | 1.02% | 0.57% |
| Angular | 69 | - | DROPPED | 0.97% | 0.00% |
| Adobe Photoshop | 70 | 328 | DROPPED | 0.97% | 0.19% |
| Moralis | 72 | - | DROPPED | 0.93% | 0.00% |
| Discord | 73 | 151 | DROPPED | 0.91% | 0.57% |
| Lens Studio | 74 | 356 | DROPPED | 0.88% | 0.19% |
| Wix | 76 | - | DROPPED | 0.84% | 0.00% |
| NLP (tag) | 79 | 133 | DROPPED | 0.80% | 0.76% |
| MetaMask | 80 | - | DROPPED | 0.79% | 0.00% |
| Sass | 81 | - | DROPPED | 0.78% | 0.00% |
| CockroachDB | 83 | - | DROPPED | 0.72% | 0.00% |
| Tkinter | 84 | - | DROPPED | 0.70% | 0.00% |
| Ethereum | 85 | 209 | DROPPED | 0.70% | 0.38% |
| Truffle | 87 | - | DROPPED | 0.68% | 0.00% |
| GraphQL | 88 | - | DROPPED | 0.68% | 0.00% |
| Filecoin | 89 | - | DROPPED | 0.67% | 0.00% |
| Adobe Illustrator | 93 | 199 | DROPPED | 0.64% | 0.38% |
| Netlify | 96 | 217 | DROPPED | 0.62% | 0.38% |
| Raspberry Pi | 97 | 136 | DROPPED | 0.61% | 0.76% |
| Firestore | 98 | 153 | DROPPED | 0.61% | 0.57% |
| Jupyter | 99 | - | DROPPED | 0.60% | 0.00% |
| Beautiful Soup | 100 | 335 | DROPPED | 0.59% | 0.19% |
| Motoko | 101 | - | DROPPED | 0.59% | 0.00% |
| Chakra UI | 102 | - | DROPPED | 0.58% | 0.00% |
| Axios | 105 | 201 | DROPPED | 0.56% | 0.38% |
| XML | 106 | - | DROPPED | 0.56% | 0.00% |
| Xcode | 107 | 172 | DROPPED | 0.55% | 0.57% |
| Alchemy | 108 | - | DROPPED | 0.54% | 0.00% |
| Cohere | 109 | - | DROPPED | 0.54% | 0.00% |
| Matplotlib | 110 | 360 | DROPPED | 0.54% | 0.19% |
| Keras | 111 | - | DROPPED | 0.52% | 0.00% |
| Velo by Wix | 113 | - | DROPPED | 0.51% | 0.00% |
| remix | 115 | - | DROPPED | 0.49% | 0.00% |
| web3.js | 116 | 1088 | DROPPED | 0.49% | 0.19% |
| Chrome | 117 | 149 | DROPPED | 0.48% | 0.57% |
| Mongoose | 118 | 164 | DROPPED | 0.47% | 0.57% |
| NFT (tag) | 119 | - | DROPPED | 0.45% | 0.00% |
| Domain.com | 120 | - | DROPPED | 0.44% | 0.00% |

## Bias control

The third cut drops every hackathon whose name, theme tags, JSON-LD keywords, sponsor names, host or organiser match an AI pattern (AI, ML, LLM, GenAI, agents, OpenAI, Gemini, Google AI, Anthropic/Claude, Azure OpenAI, Microsoft AI, Llama/Meta AI, Mistral, NVIDIA, Hugging Face and other model vendors; see `AI_PATTERN` in `hackrace/clean.py`). Devpost's `Machine Learning/AI` theme counts as a mention.

| | P1 | P2 |
|---|---:|---:|
| Hackathons with projects that mention AI | 138 of 894 (15.4%) | 423 of 699 (60.5%) |
| Tagged projects from those hackathons | 13.5% | 74.2% |
| Any LLM/model API, all projects | 3.1% | 48.4% |
| Any LLM/model API, AI-mentioning hackathons excluded | 2.5% | 35.8% |

- Spearman correlation of P2 ranks, all projects vs AI-mentioning hackathons excluded, over the 156 technologies in both universes: 0.880.
- Technologies whose status (up / down / same / NEW / DROPPED) differs between the two cuts: 17.
- Risers in both top-10 riser lists: AI (generic tag), Docker, Expo, FastAPI, OpenAI, REST API, SQLite, Three.js, Vercel.

## Context (external, not derived from this dataset)

Devpost's AI Trends Report 2026 (https://info.devpost.com/guides/ai-trends-report) reports that 1 in 4 community hackathon submissions and 1 in 10 enterprise submissions are now agents, and that enterprise AI hackathons grew 83% year over year.

## Limitations

- Built-with tags are self-reported by participants; absence of a tag does not mean absence of the technology.
- Devpost only: hackathons run on other platforms (MLH-only events, Luma, company sites) are not included.
- The hackathon mix shifts over time (more sponsor-run, online and AI-themed events in P2); the bias-control cut addresses only the AI-sponsor part of that shift.
- P1 comes mainly from the Hugging Face snapshot `alvanlii/devpost-hackathon-projects` (last updated January 2025, no licence declared). Its `prize` field is per project, not per hackathon; 394 P1 projects submitted to several hackathons had prizes re-attributed from their live project pages (392 succeeded, 2 kept the HF value).
- P2 winners are undercounted where winners were not yet announced: 87.8% of P2 hackathons with projects had announced winners when the listing was fetched.
- P2 project coverage: 1.5% of gallery project URLs were parsed (see Data).
- 19.4% of tag rows have no entry in `aliases.yaml` and are grouped only by punctuation-insensitive spelling; the top 300 are listed in `unmapped_tags.csv`.
- Projects whose URL appears in both windows are counted once, in P2 (5 such URLs).
- Devpost's Terms of Service (Section 4) prohibit automated scraping of the site; the P2 data was scraped at the repository owner's direction (see README).
