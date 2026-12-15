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
| Hackathons with at least one project in the dataset | 897 | 979 |
| Projects (deduplicated on URL) | 31,815 | 4,329 |
| Projects with at least one tag (share denominator) | 31,808 | 4,313 |
| Winning projects with at least one tag | 7,207 | 435 |
| Median raw tags per tagged project | 4.0 | 8.0 |
| Median distinct canonical technologies per tagged project | 4.0 | 8.0 |

Sources: P1 from hf 31,805, P1 from scrape 10, P2 from scrape 4,329.

P1 coverage of the Hugging Face snapshot against the live Devpost listing: 1,015 of 1,184 P1 hackathons are in the HF listing (85.7%), 887 with projects (74.9%). The second figure is under the 80% threshold, so the P1 hackathons missing from HF were scraped.

Gallery pages of scraped hackathons list 145,013 project URLs; their headers state 145,879 submissions. The difference is submissions counted by Devpost but not shown in the public gallery (no page shows a duplicate; some pages show fewer than 24 entries).

Project pages parsed from scraped galleries: 4,339 of 135,467 gallery project URLs (3.2%); not yet fetched: 131,128; gone (404/410): 0. Project pages are crawled in a seeded random order, so a partial crawl is a uniform random sample of gallery projects; 95% confidence intervals are given for headline shares.

## Headline stats

| Cut | Window | Tagged projects | Hackathons | Any LLM/model API | 95% CI | Agent framework | Vector DB | AI coding tool | Generic AI tag | Any of these |
|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| All projects | P1 | 31,808 | 897 | 3.2% | 3.0 to 3.4 | 0.0% | 0.0% | 0.0% | 3.5% | 6.3% |
| All projects | P2 | 4,313 | 979 | 49.3% | 47.8 to 50.8 | 12.3% | 1.9% | 11.9% | 14.6% | 62.1% |
| Winners only | P1 | 7,207 | 791 | 4.8% | 4.3 to 5.3 | 0.0% | 0.0% | 0.1% | 4.4% | 8.6% |
| Winners only | P2 | 435 | 308 | 51.0% | 46.4 to 55.7 | 6.0% | 2.5% | 6.7% | 14.0% | 59.5% |
| AI-mentioning hackathons excluded | P1 | 27,524 | 759 | 2.5% | 2.3 to 2.7 | 0.0% | 0.0% | 0.0% | 3.0% | 5.2% |
| AI-mentioning hackathons excluded | P2 | 1,079 | 410 | 36.2% | 33.4 to 39.1 | 2.7% | 0.8% | 7.8% | 9.4% | 45.4% |

LLM/model API = any technology in the `LLM/model API` category of `aliases.yaml` (OpenAI, Gemini, Claude, Llama, Groq, Hugging Face, ElevenLabs, Whisper and others). AI coding tool = Cursor, Claude Code, GitHub Copilot, Windsurf, Lovable, Bolt.new, v0, Kiro and similar. Generic AI tag = tags such as `ai`, `llm`, `genai`, `machine-learning`, `rag`.

## All projects

Universe: 184 technologies; 64 NEW, 64 DROPPED. Full table: `data/rankings_all.csv`.

### P2 top 10

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Python | 2 | 1 | +1 | 31.07% | 39.39% |
| React | 5 | 2 | +3 | 19.94% | 35.66% |
| TypeScript | 11 | 3 | +8 | 5.62% | 34.71% |
| JavaScript | 1 | 4 | -3 | 31.47% | 27.94% |
| CSS | 4 | 5 | -1 | 24.06% | 22.65% |
| Gemini | 2282 | 6 | +2276 | 0.01% | 22.63% |
| HTML | 3 | 7 | -4 | 26.09% | 21.19% |
| Node.js | 6 | 8 | -2 | 11.27% | 19.50% |
| Tailwind CSS | 25 | 9 | +16 | 2.65% | 18.83% |
| Next.js | 16 | 10 | +6 | 4.09% | 16.16% |

### Top 10 risers (in both top-120 lists)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Three.js | 113 | 33 | +80 | 0.48% | 3.80% |
| OpenAI | 92 | 13 | +79 | 0.70% | 11.04% |
| FastAPI | 88 | 11 | +77 | 0.73% | 15.95% |
| AI (generic tag) | 86 | 17 | +69 | 0.74% | 9.32% |
| REST API | 94 | 26 | +68 | 0.66% | 5.84% |
| Expo | 106 | 48 | +58 | 0.58% | 2.99% |
| Vercel | 70 | 18 | +52 | 0.99% | 9.30% |
| Firestore | 103 | 54 | +49 | 0.59% | 2.74% |
| SQLite | 62 | 21 | +41 | 1.12% | 7.23% |
| iOS | 111 | 73 | +38 | 0.49% | 1.81% |

### Top 10 fallers (in both top-120 lists)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Rust | 39 | 119 | -80 | 1.78% | 0.95% |
| Java | 13 | 91 | -78 | 4.87% | 1.41% |
| Dart | 33 | 99 | -66 | 1.96% | 1.21% |
| Unity | 26 | 83 | -57 | 2.60% | 1.65% |
| Flutter | 18 | 74 | -56 | 3.64% | 1.79% |
| C# | 24 | 78 | -54 | 2.72% | 1.74% |
| Figma | 8 | 61 | -53 | 7.49% | 2.23% |
| NLP (tag) | 68 | 118 | -50 | 1.02% | 0.95% |
| Arduino | 42 | 87 | -45 | 1.66% | 1.51% |
| SQL | 52 | 96 | -44 | 1.36% | 1.30% |

### NEW entries (in the P2 top 120, not in the P1 top 120)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Gemini | 2282 | 6 | NEW | 0.01% | 22.63% |
| Vite | 160 | 12 | NEW | 0.30% | 14.49% |
| Claude | - | 16 | NEW | 0.00% | 9.74% |
| Supabase | 227 | 20 | NEW | 0.18% | 7.35% |
| OpenAI Codex | 1057 | 23 | NEW | 0.02% | 6.45% |
| MCP | - | 24 | NEW | 0.00% | 6.21% |
| Render | 667 | 28 | NEW | 0.03% | 4.34% |
| Vitest | 3493 | 29 | NEW | 0.00% | 4.22% |
| ElevenLabs | - | 31 | NEW | 0.00% | 3.85% |
| Playwright | 2285 | 34 | NEW | 0.01% | 3.78% |
| Zod | 2288 | 35 | NEW | 0.01% | 3.73% |
| AI agents (tag) | - | 38 | NEW | 0.00% | 3.57% |
| PayPal | 726 | 40 | NEW | 0.03% | 3.36% |
| Pydantic | 3489 | 42 | NEW | 0.00% | 3.34% |
| Google Cloud Run | 455 | 46 | NEW | 0.06% | 3.06% |
| WebSockets | 176 | 47 | NEW | 0.28% | 3.04% |
| Groq | 3484 | 50 | NEW | 0.00% | 2.97% |
| Pytest | 3490 | 51 | NEW | 0.00% | 2.81% |
| Uvicorn | 785 | 52 | NEW | 0.03% | 2.81% |
| RevenueCat | - | 53 | NEW | 0.00% | 2.76% |
| Cloudflare | 192 | 55 | NEW | 0.23% | 2.67% |
| Framer Motion | 332 | 56 | NEW | 0.10% | 2.57% |
| LLM (generic tag) | 3485 | 65 | NEW | 0.00% | 2.04% |
| Vertex AI | 1059 | 66 | NEW | 0.02% | 2.04% |
| Redis | 139 | 67 | NEW | 0.36% | 1.99% |
| Google ADK | - | 68 | NEW | 0.00% | 1.95% |
| Lucide | - | 69 | NEW | 0.00% | 1.88% |
| Amazon Bedrock | - | 70 | NEW | 0.00% | 1.83% |
| Web (tag) | 166 | 72 | NEW | 0.30% | 1.81% |
| SwiftUI | 147 | 75 | NEW | 0.35% | 1.79% |
| Zustand | 1060 | 76 | NEW | 0.02% | 1.79% |
| shadcn/ui | - | 77 | NEW | 0.00% | 1.76% |
| MediaPipe | 121 | 79 | NEW | 0.44% | 1.72% |
| Leaflet | 194 | 80 | NEW | 0.23% | 1.69% |
| SQLAlchemy | 164 | 82 | NEW | 0.30% | 1.65% |
| OpenStreetMap | 283 | 84 | NEW | 0.13% | 1.62% |
| NVIDIA NIM | - | 85 | NEW | 0.00% | 1.58% |
| Recharts | 666 | 88 | NEW | 0.03% | 1.48% |
| GitHub Actions | 391 | 89 | NEW | 0.07% | 1.46% |
| Prisma | 155 | 90 | NEW | 0.32% | 1.44% |
| Claude Code | - | 92 | NEW | 0.00% | 1.39% |
| Cloud (tag) | 129 | 93 | NEW | 0.40% | 1.39% |
| OpenRouter | - | 94 | NEW | 0.00% | 1.37% |
| Ollama | - | 95 | NEW | 0.00% | 1.32% |
| Pillow | 196 | 97 | NEW | 0.22% | 1.25% |
| JWT | 235 | 98 | NEW | 0.16% | 1.23% |
| Railway | 562 | 100 | NEW | 0.04% | 1.21% |
| Computer vision (tag) | 186 | 101 | NEW | 0.25% | 1.18% |
| FFmpeg | 406 | 102 | NEW | 0.07% | 1.18% |
| Nebius AI | - | 103 | NEW | 0.00% | 1.18% |
| AG Grid | - | 104 | NEW | 0.00% | 1.16% |
| Hugging Face | 229 | 105 | NEW | 0.17% | 1.16% |
| LangGraph | - | 106 | NEW | 0.00% | 1.16% |
| Web Speech API | 303 | 107 | NEW | 0.12% | 1.16% |
| Hono | - | 108 | NEW | 0.00% | 1.09% |
| WebGL | 236 | 109 | NEW | 0.16% | 1.09% |
| ESP32 | 174 | 110 | NEW | 0.28% | 1.07% |
| web-audio-api | 3388 | 111 | NEW | 0.01% | 1.07% |
| npm | 141 | 112 | NEW | 0.36% | 1.04% |
| Cursor | - | 113 | NEW | 0.00% | 1.02% |
| RAG (tag) | - | 114 | NEW | 0.00% | 1.00% |
| Tavily | - | 115 | NEW | 0.00% | 0.97% |
| AWS Lambda | 171 | 116 | NEW | 0.29% | 0.95% |
| Whisper | 727 | 120 | NEW | 0.03% | 0.95% |

### DROPPED (in the P1 top 120, not in the P2 top 120)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Solidity | 7 | 167 | DROPPED | 7.94% | 0.63% |
| Bootstrap | 15 | 351 | DROPPED | 4.34% | 0.26% |
| Twilio | 19 | 165 | DROPPED | 2.92% | 0.65% |
| TensorFlow | 22 | 143 | DROPPED | 2.83% | 0.74% |
| IPFS | 27 | 1004 | DROPPED | 2.60% | 0.07% |
| Django | 30 | 328 | DROPPED | 2.18% | 0.28% |
| Hardhat | 32 | 353 | DROPPED | 1.97% | 0.26% |
| Android Studio | 36 | 252 | DROPPED | 1.84% | 0.37% |
| MySQL | 37 | 155 | DROPPED | 1.84% | 0.70% |
| Heroku | 38 | 2205 | DROPPED | 1.79% | 0.02% |
| Google Maps | 40 | 133 | DROPPED | 1.75% | 0.83% |
| Polygon | 45 | 1008 | DROPPED | 1.58% | 0.07% |
| Replit | 46 | 214 | DROPPED | 1.53% | 0.46% |
| Chainlink | 47 | - | DROPPED | 1.49% | 0.00% |
| PHP | 48 | 260 | DROPPED | 1.44% | 0.37% |
| Vue.js | 49 | 357 | DROPPED | 1.41% | 0.26% |
| Azure | 53 | 253 | DROPPED | 1.36% | 0.37% |
| ethers.js | 55 | 361 | DROPPED | 1.29% | 0.26% |
| Blockchain (tag) | 57 | 236 | DROPPED | 1.24% | 0.39% |
| Canva | 58 | 237 | DROPPED | 1.23% | 0.39% |
| Visual Studio | 60 | 336 | DROPPED | 1.22% | 0.28% |
| Web3 (tag) | 61 | 591 | DROPPED | 1.13% | 0.14% |
| Go | 65 | 142 | DROPPED | 1.06% | 0.74% |
| Pygame | 66 | 465 | DROPPED | 1.04% | 0.19% |
| jQuery | 67 | - | DROPPED | 1.02% | 0.00% |
| Material UI | 69 | 672 | DROPPED | 1.01% | 0.12% |
| NEAR | 71 | - | DROPPED | 0.93% | 0.00% |
| Angular | 72 | 509 | DROPPED | 0.91% | 0.16% |
| Adobe Photoshop | 73 | 668 | DROPPED | 0.90% | 0.12% |
| Discord | 74 | 584 | DROPPED | 0.90% | 0.14% |
| Blender | 76 | 122 | DROPPED | 0.86% | 0.93% |
| Jupyter | 77 | 354 | DROPPED | 0.85% | 0.26% |
| Keras | 79 | 463 | DROPPED | 0.84% | 0.19% |
| Moralis | 80 | - | DROPPED | 0.83% | 0.00% |
| CockroachDB | 81 | 288 | DROPPED | 0.83% | 0.32% |
| Wix | 82 | - | DROPPED | 0.81% | 0.00% |
| Lens Studio | 83 | 293 | DROPPED | 0.77% | 0.32% |
| Sass | 84 | 2215 | DROPPED | 0.76% | 0.02% |
| C | 85 | 254 | DROPPED | 0.75% | 0.37% |
| Tkinter | 87 | 589 | DROPPED | 0.74% | 0.14% |
| MetaMask | 89 | 800 | DROPPED | 0.71% | 0.09% |
| Cohere | 90 | 1383 | DROPPED | 0.71% | 0.05% |
| Socket.IO | 91 | 215 | DROPPED | 0.70% | 0.46% |
| Matplotlib | 95 | 164 | DROPPED | 0.66% | 0.65% |
| GraphQL | 96 | 462 | DROPPED | 0.64% | 0.19% |
| Raspberry Pi | 97 | 148 | DROPPED | 0.64% | 0.72% |
| Ethereum | 98 | 460 | DROPPED | 0.63% | 0.19% |
| Adobe Illustrator | 99 | 667 | DROPPED | 0.62% | 0.12% |
| Truffle | 100 | 2219 | DROPPED | 0.61% | 0.02% |
| Netlify | 101 | 125 | DROPPED | 0.60% | 0.88% |
| Beautiful Soup | 102 | 510 | DROPPED | 0.60% | 0.16% |
| Filecoin | 104 | - | DROPPED | 0.58% | 0.00% |
| Chakra UI | 105 | - | DROPPED | 0.58% | 0.00% |
| XML | 107 | 678 | DROPPED | 0.58% | 0.12% |
| Xcode | 108 | 135 | DROPPED | 0.57% | 0.83% |
| Axios | 109 | 226 | DROPPED | 0.54% | 0.42% |
| Motoko | 110 | - | DROPPED | 0.51% | 0.00% |
| Velo by Wix | 112 | - | DROPPED | 0.48% | 0.00% |
| Google Colab | 114 | 291 | DROPPED | 0.47% | 0.32% |
| Alchemy | 115 | - | DROPPED | 0.47% | 0.00% |
| Mongoose | 117 | 240 | DROPPED | 0.46% | 0.39% |
| AssemblyAI | 118 | 1380 | DROPPED | 0.46% | 0.05% |
| Domain.com | 119 | - | DROPPED | 0.45% | 0.00% |
| Twitter / X API | 120 | 2220 | DROPPED | 0.45% | 0.02% |

## Winners only

Universe: 184 technologies; 64 NEW, 64 DROPPED. Full table: `data/rankings_winners.csv`.

### P2 top 10

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Python | 2 | 1 | +1 | 31.71% | 41.38% |
| React | 5 | 2 | +3 | 25.39% | 38.16% |
| TypeScript | 11 | 3 | +8 | 7.92% | 36.78% |
| JavaScript | 1 | 4 | -3 | 34.91% | 32.41% |
| Gemini | 1494 | 5 | +1489 | 0.01% | 26.67% |
| CSS | 4 | 6 | -2 | 25.84% | 25.29% |
| Tailwind CSS | 19 | 7 | +12 | 4.05% | 22.07% |
| HTML | 3 | 8 | -5 | 27.72% | 20.00% |
| Next.js | 14 | 9 | +5 | 5.80% | 19.77% |
| Node.js | 6 | 10 | -4 | 14.11% | 18.39% |

### Top 10 risers (in both top-120 lists)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| REST API | 113 | 23 | +90 | 0.67% | 5.75% |
| Three.js | 101 | 26 | +75 | 0.82% | 5.52% |
| FastAPI | 81 | 11 | +70 | 1.08% | 17.24% |
| AI (generic tag) | 87 | 18 | +69 | 0.99% | 7.59% |
| Expo | 115 | 47 | +68 | 0.62% | 2.76% |
| MediaPipe | 103 | 40 | +63 | 0.78% | 3.22% |
| OpenAI | 79 | 22 | +57 | 1.12% | 5.75% |
| SQLite | 65 | 20 | +45 | 1.37% | 7.36% |
| Vercel | 60 | 16 | +44 | 1.43% | 9.66% |
| Google APIs (other) | 83 | 54 | +29 | 1.07% | 2.53% |

### Top 10 fallers (in both top-120 lists)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| TensorFlow | 22 | 104 | -82 | 3.66% | 1.38% |
| Google Cloud | 16 | 84 | -68 | 5.36% | 1.61% |
| Figma | 7 | 72 | -65 | 9.56% | 1.84% |
| Google Maps | 34 | 97 | -63 | 2.43% | 1.38% |
| Unity | 26 | 80 | -54 | 3.23% | 1.84% |
| AWS | 24 | 64 | -40 | 3.39% | 2.07% |
| C# | 25 | 65 | -40 | 3.29% | 2.07% |
| Canva | 55 | 94 | -39 | 1.54% | 1.38% |
| Android | 82 | 109 | -27 | 1.07% | 1.15% |
| Flask | 9 | 35 | -26 | 8.92% | 3.91% |

### NEW entries (in the P2 top 120, not in the P1 top 120)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Gemini | 1494 | 5 | NEW | 0.01% | 26.67% |
| Vite | 146 | 12 | NEW | 0.46% | 15.63% |
| Claude | - | 13 | NEW | 0.00% | 11.49% |
| ElevenLabs | - | 17 | NEW | 0.00% | 8.97% |
| Supabase | 213 | 21 | NEW | 0.26% | 7.13% |
| ESP32 | 148 | 33 | NEW | 0.44% | 4.14% |
| Pydantic | 1499 | 38 | NEW | 0.01% | 3.68% |
| Uvicorn | 1505 | 39 | NEW | 0.01% | 3.68% |
| WebSockets | 155 | 42 | NEW | 0.42% | 3.22% |
| Framer Motion | 296 | 44 | NEW | 0.15% | 2.99% |
| OpenStreetMap | 225 | 45 | NEW | 0.25% | 2.99% |
| Groq | - | 48 | NEW | 0.00% | 2.76% |
| Pytest | 1500 | 49 | NEW | 0.01% | 2.76% |
| Vitest | 1506 | 50 | NEW | 0.01% | 2.76% |
| shadcn/ui | - | 52 | NEW | 0.00% | 2.76% |
| Cloudflare | 147 | 53 | NEW | 0.44% | 2.53% |
| Leaflet | 186 | 56 | NEW | 0.32% | 2.53% |
| Claude Code | - | 58 | NEW | 0.00% | 2.30% |
| Whisper | 420 | 61 | NEW | 0.08% | 2.30% |
| tigerdata | - | 62 | NEW | 0.00% | 2.30% |
| AI agents (tag) | - | 63 | NEW | 0.00% | 2.07% |
| Prisma | 132 | 66 | NEW | 0.51% | 2.07% |
| Stripe | 267 | 68 | NEW | 0.19% | 2.07% |
| YOLO | 316 | 69 | NEW | 0.14% | 2.07% |
| Zustand | 574 | 70 | NEW | 0.06% | 2.07% |
| vultr | 4331 | 71 | NEW | 0.01% | 2.07% |
| Lucide | - | 73 | NEW | 0.00% | 1.84% |
| MCP | - | 74 | NEW | 0.00% | 1.84% |
| Playwright | 966 | 75 | NEW | 0.03% | 1.84% |
| RAG (tag) | - | 76 | NEW | 0.00% | 1.84% |
| Render | 967 | 77 | NEW | 0.03% | 1.84% |
| Snowflake | - | 78 | NEW | 0.00% | 1.84% |
| Solana | 176 | 79 | NEW | 0.36% | 1.84% |
| Zod | - | 81 | NEW | 0.00% | 1.84% |
| Computer vision (tag) | 161 | 82 | NEW | 0.39% | 1.61% |
| Gemma | - | 83 | NEW | 0.00% | 1.61% |
| Hugging Face | 221 | 85 | NEW | 0.25% | 1.61% |
| LLM (generic tag) | - | 86 | NEW | 0.00% | 1.61% |
| ONNX | 1497 | 88 | NEW | 0.01% | 1.61% |
| Ollama | - | 89 | NEW | 0.00% | 1.61% |
| OpenRouter | - | 90 | NEW | 0.00% | 1.61% |
| Railway | 416 | 91 | NEW | 0.08% | 1.61% |
| llama.cpp | - | 92 | NEW | 0.00% | 1.61% |
| Amazon Bedrock | - | 93 | NEW | 0.00% | 1.38% |
| Chrome | 140 | 95 | NEW | 0.47% | 1.38% |
| ESLint | 412 | 96 | NEW | 0.08% | 1.38% |
| JWT | 204 | 98 | NEW | 0.28% | 1.38% |
| Kotlin | 136 | 99 | NEW | 0.50% | 1.38% |
| LangGraph | - | 100 | NEW | 0.00% | 1.38% |
| Recharts | 417 | 101 | NEW | 0.08% | 1.38% |
| SQLAlchemy | 153 | 102 | NEW | 0.42% | 1.38% |
| Sensors | 314 | 103 | NEW | 0.14% | 1.38% |
| svg | 405 | 106 | NEW | 0.10% | 1.38% |
| timescaledb | 1405 | 107 | NEW | 0.03% | 1.38% |
| xAI Grok | - | 108 | NEW | 0.00% | 1.38% |
| Bash | 139 | 110 | NEW | 0.47% | 1.15% |
| FFmpeg | 341 | 111 | NEW | 0.11% | 1.15% |
| Fastify | 310 | 112 | NEW | 0.14% | 1.15% |
| Framer | 413 | 114 | NEW | 0.08% | 1.15% |
| GitHub Actions | 290 | 115 | NEW | 0.17% | 1.15% |
| OpenAI Codex | 472 | 116 | NEW | 0.07% | 1.15% |
| Pillow | 188 | 117 | NEW | 0.31% | 1.15% |
| Plotly | 183 | 118 | NEW | 0.33% | 1.15% |
| WebGL | 160 | 120 | NEW | 0.40% | 1.15% |

### DROPPED (in the P1 top 120, not in the P2 top 120)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Solidity | 8 | 173 | DROPPED | 9.41% | 0.69% |
| Twilio | 15 | 176 | DROPPED | 5.80% | 0.69% |
| Bootstrap | 17 | 354 | DROPPED | 4.90% | 0.23% |
| IPFS | 20 | 378 | DROPPED | 3.91% | 0.23% |
| Java | 21 | 158 | DROPPED | 3.90% | 0.69% |
| Flutter | 23 | 153 | DROPPED | 3.40% | 0.69% |
| Django | 30 | - | DROPPED | 2.73% | 0.00% |
| Hardhat | 33 | 377 | DROPPED | 2.50% | 0.23% |
| Heroku | 37 | - | DROPPED | 2.34% | 0.00% |
| Rust | 38 | 171 | DROPPED | 2.32% | 0.69% |
| Polygon | 40 | - | DROPPED | 2.25% | 0.00% |
| Chainlink | 42 | - | DROPPED | 2.16% | 0.00% |
| Azure | 44 | 218 | DROPPED | 1.83% | 0.46% |
| ethers.js | 45 | 277 | DROPPED | 1.83% | 0.46% |
| Dart | 47 | 363 | DROPPED | 1.79% | 0.23% |
| MySQL | 48 | 389 | DROPPED | 1.79% | 0.23% |
| Vue.js | 49 | 251 | DROPPED | 1.73% | 0.46% |
| Android Studio | 52 | 216 | DROPPED | 1.71% | 0.46% |
| jQuery | 54 | - | DROPPED | 1.60% | 0.00% |
| CockroachDB | 57 | - | DROPPED | 1.47% | 0.00% |
| Web3 (tag) | 58 | 252 | DROPPED | 1.44% | 0.46% |
| Blockchain (tag) | 59 | 220 | DROPPED | 1.43% | 0.46% |
| Go | 61 | 229 | DROPPED | 1.39% | 0.46% |
| Replit | 62 | 244 | DROPPED | 1.39% | 0.46% |
| Wix | 67 | - | DROPPED | 1.36% | 0.00% |
| Material UI | 69 | 386 | DROPPED | 1.30% | 0.23% |
| Visual Studio | 70 | 413 | DROPPED | 1.23% | 0.23% |
| Adobe Photoshop | 72 | - | DROPPED | 1.19% | 0.00% |
| Angular | 73 | 217 | DROPPED | 1.17% | 0.46% |
| DeSo | 74 | - | DROPPED | 1.17% | 0.00% |
| Pygame | 75 | 401 | DROPPED | 1.15% | 0.23% |
| Domain.com | 76 | - | DROPPED | 1.14% | 0.00% |
| Moralis | 77 | - | DROPPED | 1.14% | 0.00% |
| Blender | 78 | 219 | DROPPED | 1.12% | 0.46% |
| PHP | 80 | 396 | DROPPED | 1.10% | 0.23% |
| Keras | 84 | 234 | DROPPED | 1.05% | 0.46% |
| Sass | 85 | - | DROPPED | 1.05% | 0.00% |
| NEAR | 86 | - | DROPPED | 1.04% | 0.00% |
| Velo by Wix | 88 | - | DROPPED | 0.99% | 0.00% |
| Filecoin | 89 | - | DROPPED | 0.97% | 0.00% |
| Chakra UI | 90 | - | DROPPED | 0.96% | 0.00% |
| Jupyter | 91 | 233 | DROPPED | 0.94% | 0.46% |
| MetaMask | 92 | 387 | DROPPED | 0.94% | 0.23% |
| Cohere | 93 | - | DROPPED | 0.92% | 0.00% |
| Matplotlib | 94 | 166 | DROPPED | 0.92% | 0.69% |
| Netlify | 95 | 392 | DROPPED | 0.89% | 0.23% |
| Discord | 98 | 366 | DROPPED | 0.85% | 0.23% |
| C | 99 | 356 | DROPPED | 0.83% | 0.23% |
| Auth0 | 100 | 123 | DROPPED | 0.82% | 0.92% |
| Adobe Illustrator | 102 | - | DROPPED | 0.78% | 0.00% |
| web3.storage | 104 | - | DROPPED | 0.78% | 0.00% |
| GraphQL | 105 | 376 | DROPPED | 0.75% | 0.23% |
| Ethereum | 106 | - | DROPPED | 0.71% | 0.00% |
| Tkinter | 107 | - | DROPPED | 0.71% | 0.00% |
| Xcode | 108 | 179 | DROPPED | 0.71% | 0.69% |
| Hedera | 109 | - | DROPPED | 0.69% | 0.00% |
| Beautiful Soup | 110 | 352 | DROPPED | 0.68% | 0.23% |
| Truffle | 111 | 412 | DROPPED | 0.68% | 0.23% |
| Axios | 112 | 349 | DROPPED | 0.67% | 0.23% |
| AssemblyAI | 114 | - | DROPPED | 0.65% | 0.00% |
| Mongoose | 116 | 236 | DROPPED | 0.62% | 0.46% |
| Redux | 117 | 402 | DROPPED | 0.62% | 0.23% |
| OpenZeppelin | 119 | - | DROPPED | 0.61% | 0.00% |
| SwiftUI | 120 | 130 | DROPPED | 0.61% | 0.92% |

## AI-mentioning hackathons excluded

Universe: 181 technologies; 61 NEW, 61 DROPPED. Full table: `data/rankings_no_ai_sponsor.csv`.

### P2 top 10

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| React | 5 | 1 | +4 | 20.70% | 33.55% |
| Python | 2 | 2 | +0 | 28.48% | 33.18% |
| TypeScript | 11 | 3 | +8 | 5.93% | 30.77% |
| JavaScript | 1 | 4 | -3 | 32.30% | 30.58% |
| CSS | 4 | 5 | -1 | 24.15% | 26.14% |
| HTML | 3 | 6 | -3 | 26.18% | 25.12% |
| Tailwind CSS | 25 | 7 | +18 | 2.75% | 18.26% |
| Gemini | 2023 | 8 | +2015 | 0.01% | 17.79% |
| Node.js | 6 | 9 | -3 | 11.40% | 17.70% |
| Next.js | 15 | 10 | +5 | 4.37% | 14.55% |

### Top 10 risers (in both top-120 lists)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Three.js | 112 | 29 | +83 | 0.52% | 3.89% |
| AI (generic tag) | 100 | 18 | +82 | 0.60% | 6.77% |
| FastAPI | 90 | 13 | +77 | 0.67% | 9.73% |
| OpenAI | 94 | 19 | +75 | 0.62% | 6.77% |
| Expo | 104 | 39 | +65 | 0.57% | 2.87% |
| REST API | 86 | 22 | +64 | 0.70% | 5.19% |
| Vercel | 66 | 15 | +51 | 1.07% | 8.99% |
| Streamlit | 95 | 51 | +44 | 0.62% | 2.22% |
| Google APIs (other) | 78 | 41 | +37 | 0.83% | 2.60% |
| SQLite | 63 | 28 | +35 | 1.09% | 3.99% |

### Top 10 fallers (in both top-120 lists)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Rust | 31 | 115 | -84 | 2.03% | 0.93% |
| TensorFlow | 33 | 116 | -83 | 2.01% | 0.93% |
| Google Cloud | 19 | 83 | -64 | 2.94% | 1.30% |
| Dart | 32 | 94 | -62 | 2.01% | 1.11% |
| Canva | 53 | 109 | -56 | 1.28% | 0.93% |
| Android | 61 | 117 | -56 | 1.11% | 0.83% |
| Java | 13 | 61 | -48 | 4.88% | 1.76% |
| Flutter | 18 | 64 | -46 | 3.68% | 1.67% |
| C | 82 | 118 | -36 | 0.78% | 0.83% |
| Machine learning (tag) | 37 | 72 | -35 | 1.82% | 1.58% |

### NEW entries (in the P2 top 120, not in the P1 top 120)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Gemini | 2023 | 8 | NEW | 0.01% | 17.79% |
| Vite | 151 | 11 | NEW | 0.34% | 14.46% |
| Claude | - | 16 | NEW | 0.00% | 8.90% |
| Supabase | 208 | 17 | NEW | 0.20% | 8.06% |
| ElevenLabs | - | 21 | NEW | 0.00% | 5.28% |
| Devvit (Reddit) | - | 32 | NEW | 0.00% | 3.43% |
| Redis | 135 | 35 | NEW | 0.38% | 3.15% |
| WebSockets | 175 | 42 | NEW | 0.26% | 2.60% |
| Framer Motion | 324 | 44 | NEW | 0.11% | 2.41% |
| Hono | - | 46 | NEW | 0.00% | 2.32% |
| Lucide | - | 49 | NEW | 0.00% | 2.22% |
| OpenStreetMap | 258 | 50 | NEW | 0.14% | 2.22% |
| Vitest | 3091 | 53 | NEW | 0.00% | 2.13% |
| Leaflet | 194 | 54 | NEW | 0.22% | 2.04% |
| Groq | - | 55 | NEW | 0.00% | 1.95% |
| WebGL | 218 | 56 | NEW | 0.19% | 1.95% |
| Zod | 3092 | 57 | NEW | 0.00% | 1.95% |
| Render | 643 | 58 | NEW | 0.04% | 1.85% |
| reddit | 902 | 60 | NEW | 0.03% | 1.85% |
| Phaser | 234 | 62 | NEW | 0.17% | 1.76% |
| Web (tag) | 164 | 63 | NEW | 0.29% | 1.76% |
| MediaPipe | 132 | 65 | NEW | 0.39% | 1.67% |
| Pydantic | - | 67 | NEW | 0.00% | 1.67% |
| Recharts | 642 | 68 | NEW | 0.04% | 1.67% |
| Uvicorn | 940 | 69 | NEW | 0.02% | 1.67% |
| Cloudflare | 178 | 70 | NEW | 0.25% | 1.58% |
| ESP32 | 165 | 71 | NEW | 0.29% | 1.58% |
| OpenAI Codex | 1547 | 73 | NEW | 0.01% | 1.58% |
| Zustand | 1076 | 75 | NEW | 0.02% | 1.58% |
| shadcn/ui | - | 76 | NEW | 0.00% | 1.58% |
| Cursor | - | 78 | NEW | 0.00% | 1.48% |
| JWT | 229 | 79 | NEW | 0.17% | 1.48% |
| Playwright | 2027 | 80 | NEW | 0.01% | 1.48% |
| RevenueCat | - | 81 | NEW | 0.00% | 1.48% |
| Godot | 198 | 82 | NEW | 0.21% | 1.39% |
| LLM (generic tag) | 3085 | 84 | NEW | 0.00% | 1.30% |
| Prisma | 155 | 85 | NEW | 0.33% | 1.30% |
| SQLAlchemy | 167 | 87 | NEW | 0.29% | 1.30% |
| Whisper | 754 | 88 | NEW | 0.03% | 1.30% |
| Ollama | - | 90 | NEW | 0.00% | 1.20% |
| Solana | 146 | 91 | NEW | 0.35% | 1.20% |
| npm | 139 | 92 | NEW | 0.36% | 1.20% |
| xAI Grok | - | 93 | NEW | 0.00% | 1.20% |
| Railway | 570 | 95 | NEW | 0.04% | 1.11% |
| SwiftUI | 141 | 96 | NEW | 0.36% | 1.11% |
| YOLO | 338 | 97 | NEW | 0.10% | 1.11% |
| tigerdata | - | 99 | NEW | 0.00% | 1.11% |
| AI agents (tag) | - | 100 | NEW | 0.00% | 1.02% |
| Amazon Bedrock | - | 101 | NEW | 0.00% | 1.02% |
| Drizzle ORM | 3082 | 102 | NEW | 0.00% | 1.02% |
| Figma Make | - | 103 | NEW | 0.00% | 1.02% |
| GSAP | 641 | 104 | NEW | 0.04% | 1.02% |
| MapLibre | 3086 | 105 | NEW | 0.00% | 1.02% |
| Plotly | 188 | 106 | NEW | 0.23% | 1.02% |
| localstorage | 783 | 107 | NEW | 0.03% | 1.02% |
| Auth0 | 142 | 108 | NEW | 0.36% | 0.93% |
| Cloud (tag) | 134 | 110 | NEW | 0.38% | 0.93% |
| Lovable | - | 112 | NEW | 0.00% | 0.93% |
| React Router | 243 | 114 | NEW | 0.16% | 0.93% |
| ESLint | 568 | 119 | NEW | 0.04% | 0.83% |
| FFmpeg | 404 | 120 | NEW | 0.07% | 0.83% |

### DROPPED (in the P1 top 120, not in the P2 top 120)

| Technology | P1 rank | P2 rank | Change | P1 share | P2 share |
|---|---:|---:|---:|---:|---:|
| Solidity | 7 | 170 | DROPPED | 9.01% | 0.56% |
| Bootstrap | 16 | 267 | DROPPED | 4.28% | 0.28% |
| IPFS | 20 | 571 | DROPPED | 2.94% | 0.09% |
| Twilio | 21 | 154 | DROPPED | 2.91% | 0.65% |
| Hardhat | 29 | 274 | DROPPED | 2.22% | 0.28% |
| Django | 30 | 223 | DROPPED | 2.09% | 0.37% |
| MySQL | 34 | 192 | DROPPED | 1.87% | 0.46% |
| Google Maps | 35 | 122 | DROPPED | 1.85% | 0.83% |
| Android Studio | 36 | 159 | DROPPED | 1.83% | 0.56% |
| Polygon | 38 | 583 | DROPPED | 1.77% | 0.09% |
| Heroku | 39 | 570 | DROPPED | 1.76% | 0.09% |
| Chainlink | 40 | - | DROPPED | 1.71% | 0.00% |
| Replit | 45 | 283 | DROPPED | 1.52% | 0.28% |
| Vue.js | 46 | 384 | DROPPED | 1.50% | 0.19% |
| ethers.js | 48 | 247 | DROPPED | 1.46% | 0.37% |
| PHP | 50 | 368 | DROPPED | 1.35% | 0.19% |
| Blockchain (tag) | 51 | 131 | DROPPED | 1.34% | 0.74% |
| Web3 (tag) | 56 | 385 | DROPPED | 1.27% | 0.19% |
| Visual Studio | 59 | 236 | DROPPED | 1.22% | 0.37% |
| Azure | 60 | 219 | DROPPED | 1.13% | 0.37% |
| Go | 62 | 164 | DROPPED | 1.10% | 0.56% |
| NEAR | 64 | - | DROPPED | 1.08% | 0.00% |
| Pygame | 65 | 194 | DROPPED | 1.08% | 0.46% |
| jQuery | 67 | - | DROPPED | 1.03% | 0.00% |
| Material UI | 68 | 276 | DROPPED | 1.02% | 0.28% |
| Angular | 69 | 347 | DROPPED | 0.97% | 0.19% |
| Adobe Photoshop | 70 | 264 | DROPPED | 0.97% | 0.28% |
| Moralis | 72 | - | DROPPED | 0.93% | 0.00% |
| Discord | 73 | 187 | DROPPED | 0.91% | 0.46% |
| Lens Studio | 74 | 151 | DROPPED | 0.88% | 0.65% |
| Wix | 76 | - | DROPPED | 0.84% | 0.00% |
| NLP (tag) | 79 | 125 | DROPPED | 0.80% | 0.83% |
| MetaMask | 80 | 576 | DROPPED | 0.79% | 0.09% |
| Sass | 81 | - | DROPPED | 0.78% | 0.00% |
| CockroachDB | 83 | - | DROPPED | 0.72% | 0.00% |
| Tkinter | 84 | 597 | DROPPED | 0.70% | 0.09% |
| Ethereum | 85 | 188 | DROPPED | 0.70% | 0.46% |
| Truffle | 87 | - | DROPPED | 0.68% | 0.00% |
| GraphQL | 88 | 358 | DROPPED | 0.68% | 0.19% |
| Filecoin | 89 | - | DROPPED | 0.67% | 0.00% |
| Socket.IO | 91 | 140 | DROPPED | 0.66% | 0.74% |
| Adobe Illustrator | 93 | 217 | DROPPED | 0.64% | 0.37% |
| Firestore | 98 | 136 | DROPPED | 0.61% | 0.74% |
| Jupyter | 99 | 362 | DROPPED | 0.60% | 0.19% |
| Beautiful Soup | 101 | 349 | DROPPED | 0.59% | 0.19% |
| Motoko | 102 | - | DROPPED | 0.59% | 0.00% |
| Chakra UI | 103 | - | DROPPED | 0.58% | 0.00% |
| Axios | 105 | 160 | DROPPED | 0.56% | 0.56% |
| XML | 106 | 605 | DROPPED | 0.56% | 0.09% |
| Xcode | 107 | 155 | DROPPED | 0.55% | 0.65% |
| Alchemy | 108 | - | DROPPED | 0.54% | 0.00% |
| Cohere | 109 | 351 | DROPPED | 0.54% | 0.19% |
| Matplotlib | 110 | 227 | DROPPED | 0.54% | 0.37% |
| Keras | 111 | 572 | DROPPED | 0.52% | 0.09% |
| Velo by Wix | 113 | - | DROPPED | 0.51% | 0.00% |
| remix | 115 | - | DROPPED | 0.49% | 0.00% |
| web3.js | 116 | 1939 | DROPPED | 0.49% | 0.09% |
| Chrome | 117 | 132 | DROPPED | 0.48% | 0.74% |
| Mongoose | 118 | 229 | DROPPED | 0.47% | 0.37% |
| NFT (tag) | 119 | 578 | DROPPED | 0.45% | 0.09% |
| Domain.com | 120 | - | DROPPED | 0.44% | 0.00% |

## Bias control

The third cut drops every hackathon whose name, theme tags, JSON-LD keywords, sponsor names, host or organiser match an AI pattern (AI, ML, LLM, GenAI, agents, OpenAI, Gemini, Google AI, Anthropic/Claude, Azure OpenAI, Microsoft AI, Llama/Meta AI, Mistral, NVIDIA, Hugging Face and other model vendors; see `AI_PATTERN` in `hackrace/clean.py`). Devpost's `Machine Learning/AI` theme counts as a mention.

| | P1 | P2 |
|---|---:|---:|
| Hackathons with projects that mention AI | 138 of 897 (15.4%) | 569 of 979 (58.1%) |
| Tagged projects from those hackathons | 13.5% | 75.0% |
| Any LLM/model API, all projects | 3.2% | 49.3% |
| Any LLM/model API, AI-mentioning hackathons excluded | 2.5% | 36.2% |

- Spearman correlation of P2 ranks, all projects vs AI-mentioning hackathons excluded, over the 160 technologies in both universes: 0.917.
- Technologies whose status (up / down / same / NEW / DROPPED) differs between the two cuts: 15.
- Risers in both top-10 riser lists: AI (generic tag), Expo, FastAPI, OpenAI, REST API, SQLite, Three.js, Vercel.

## Stack size: where the extra technologies come from

Mean distinct technologies (canonical tags, after alias mapping) per tagged project: 4.48 in P1, 9.72 in P2 (+5.24). Each technology is counted in one bucket: its `group` in `aliases.yaml` if it has one (AI coding tool, generic AI concept, dev tooling), otherwise its category. Unmapped tags have no entry in `aliases.yaml`. Table: `data/stack_buckets.csv`; chart: `charts/stack_waterfall_*`.

| Bucket | P1 mean per project | P2 mean per project | Change | Share of the increase |
|---|---:|---:|---:|---:|
| AI models & APIs | 0.03 | 0.70 | +0.66 | 12.6% |
| Agent frameworks & vector DBs | 0.00 | 0.16 | +0.16 | 3.0% |
| AI coding tools | 0.00 | 0.12 | +0.12 | 2.4% |
| Generic AI tags | 0.04 | 0.20 | +0.16 | 3.1% |
| Dev tooling | 0.12 | 0.55 | +0.43 | 8.3% |
| Languages | 0.99 | 1.20 | +0.21 | 4.0% |
| Frontend | 1.00 | 1.51 | +0.51 | 9.8% |
| Backend | 0.30 | 0.63 | +0.32 | 6.2% |
| Databases | 0.16 | 0.44 | +0.28 | 5.3% |
| Cloud & hosting | 0.23 | 0.46 | +0.23 | 4.4% |
| Hardware | 0.03 | 0.05 | +0.02 | 0.3% |
| Design tools | 0.13 | 0.07 | -0.06 | -1.1% |
| Other mapped | 0.65 | 0.73 | +0.08 | 1.5% |
| Unmapped tags | 0.79 | 2.90 | +2.11 | 40.2% |

- Projects tagging all of React, TypeScript, Tailwind CSS, Vite: 0.0% in P1, 3.9% in P2.
- P2 projects tagging an AI coding tool: 513; median raw tags 10.0 for them and 8.0 for other P2 projects.

## What wins: technologies among winners, within the same hackathons

Population: tagged projects from hackathons with at least one winning project in the data. For each technology, `lift = winners using it / expected winners`. Expected winners come from a multiplicative model, hackathon x number of tags (bands 1-2, 3-4, 5-6, 7-9, 10-14, 15+), fitted by iterative proportional fitting in each window: a technology is compared with projects in the same hackathons that list a similar number of tags. Lift 1 = wins as often as expected. `hackathon only` uses each hackathon's win rate without the tag-count adjustment. 95% CI: Byar's approximation to the exact Poisson interval. Shown: the 25 technologies used by most P2 projects among those with at least 40 projects and 5 expected wins. `Named prize` = winning projects whose prize name contains the technology's name or an alias (for example "Best Use of Gemini"). Table: `data/winner_lift.csv`; chart: `charts/winner_lift_*`.

| | P1 | P2 |
|---|---:|---:|
| Projects | 26,876 | 1,685 |
| Winning projects | 7,207 | 435 |
| Hackathons | 791 | 307 |
| Median raw tags, winners / other projects | 5.0 / 4.0 | 8.0 / 9.0 |

| Technology | P2 projects | P2 wins | P2 expected | P2 lift | 95% CI | P2 lift, hackathon only | P2 wins from a named prize | P1 lift | P1 lift, hackathon only |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|
| Claude | 175 | 50 | 46.9 | 1.07 | 0.79 to 1.41 | 1.10 | 1 | n/a | n/a |
| FastAPI | 258 | 75 | 71.7 | 1.05 | 0.82 to 1.31 | 1.15 | 0 | 1.13 | 1.41 |
| Next.js | 299 | 86 | 83.3 | 1.03 | 0.83 to 1.28 | 1.11 | 0 | 1.13 | 1.31 |
| TypeScript | 622 | 160 | 156.9 | 1.02 | 0.87 to 1.19 | 1.09 | 0 | 1.15 | 1.32 |
| React Native | 95 | 17 | 16.7 | 1.02 | 0.59 to 1.63 | 1.06 | 0 | 1.15 | 1.23 |
| Gemini | 321 | 116 | 115.8 | 1.00 | 0.83 to 1.20 | 1.04 | 17 | n/a | n/a |
| Python | 647 | 180 | 184.6 | 0.97 | 0.84 to 1.13 | 1.00 | 0 | 1.01 | 1.07 |
| Vite | 213 | 68 | 69.7 | 0.97 | 0.76 to 1.24 | 1.09 | 0 | 1.19 | 1.48 |
| Vercel | 173 | 42 | 43.6 | 0.96 | 0.69 to 1.30 | 1.08 | 0 | 1.05 | 1.37 |
| JavaScript | 460 | 141 | 147.8 | 0.95 | 0.80 to 1.13 | 0.98 | 0 | 0.95 | 1.06 |
| React | 611 | 166 | 176.1 | 0.94 | 0.80 to 1.10 | 1.01 | 0 | 1.06 | 1.18 |
| PostgreSQL | 194 | 43 | 46.0 | 0.94 | 0.68 to 1.26 | 1.03 | 0 | 1.15 | 1.44 |
| SQLite | 124 | 32 | 34.4 | 0.93 | 0.64 to 1.31 | 1.02 | 0 | 0.91 | 1.09 |
| Tailwind CSS | 294 | 96 | 104.2 | 0.92 | 0.75 to 1.12 | 1.04 | 0 | 1.09 | 1.32 |
| Supabase | 146 | 31 | 33.7 | 0.92 | 0.62 to 1.30 | 0.95 | 0 | 1.49 | 1.70 |
| Node.js | 333 | 80 | 87.5 | 0.91 | 0.72 to 1.14 | 0.99 | 0 | 1.01 | 1.18 |
| CSS | 375 | 110 | 120.7 | 0.91 | 0.75 to 1.10 | 0.93 | 0 | 0.87 | 0.98 |
| Docker | 107 | 20 | 22.5 | 0.89 | 0.54 to 1.37 | 1.01 | 0 | 1.17 | 1.52 |
| HTML | 332 | 87 | 98.7 | 0.88 | 0.71 to 1.09 | 0.89 | 0 | 0.87 | 0.97 |
| Express.js | 106 | 32 | 37.1 | 0.86 | 0.59 to 1.22 | 0.95 | 0 | 1.02 | 1.25 |
| API (tag) | 106 | 22 | 25.6 | 0.86 | 0.54 to 1.30 | 0.95 | 1 | 0.75 | 0.87 |
| GitHub | 179 | 42 | 49.3 | 0.85 | 0.61 to 1.15 | 0.92 | 0 | 0.95 | 1.17 |
| AI (generic tag) | 144 | 33 | 38.8 | 0.85 | 0.59 to 1.20 | 0.93 | 0 | 0.98 | 1.25 |
| OpenAI | 280 | 25 | 32.5 | 0.77 | 0.50 to 1.14 | 0.81 | 0 | 1.25 | 1.51 |
| OpenAI Codex | 205 | 5 | 6.9 | 0.73 | 0.23 to 1.69 | 0.71 | 0 | n/a | n/a |

## What projects are about: topics in write-ups

Keyword rules in `topics.yaml`: a project gets a topic when its title plus the first 200 words of its write-up (template headings removed) contain at least 2 matches of the topic's patterns. Only the opening is used because P2 write-ups are longer: median 613 words against 305 in P1. Write-ups under 30 words are excluded. A project can have several topics. Table: `data/topics.csv`; chart: `charts/topics_slope_*`.

| Topic | P1 all | P2 all | Change (pp) | P1 winners | P2 winners | P1 AI-mentioning excluded | P2 AI-mentioning excluded |
|---|---:|---:|---:|---:|---:|---:|---:|
| Health & medicine | 7.9% | 10.4% | +2.5 | 9.0% | 14.0% | 7.0% | 9.3% |
| Mental health | 2.6% | 1.9% | -0.8 | 3.0% | 2.6% | 2.5% | 2.6% |
| Education & learning | 9.6% | 11.3% | +1.7 | 11.1% | 13.8% | 9.7% | 12.4% |
| Climate & sustainability | 6.0% | 4.1% | -1.8 | 7.2% | 6.1% | 5.8% | 5.7% |
| Finance & money | 7.8% | 11.7% | +3.8 | 8.4% | 9.3% | 8.2% | 8.8% |
| Web3 & crypto | 15.7% | 2.1% | -13.6 | 17.8% | 4.0% | 17.7% | 3.2% |
| Accessibility | 1.6% | 2.7% | +1.1 | 2.5% | 4.2% | 1.5% | 2.8% |
| Productivity & work | 3.2% | 8.2% | +4.9 | 3.8% | 8.9% | 3.2% | 5.8% |
| Developer tools | 1.2% | 2.9% | +1.6 | 1.7% | 1.2% | 1.3% | 1.2% |
| Games & entertainment | 13.5% | 8.4% | -5.1 | 13.9% | 8.4% | 14.3% | 14.9% |
| Social & community | 4.2% | 3.4% | -0.8 | 5.2% | 3.7% | 4.5% | 5.7% |
| Safety & security | 3.0% | 8.7% | +5.8 | 3.7% | 9.1% | 2.9% | 9.4% |
| Food & agriculture | 4.6% | 4.6% | -0.0 | 4.8% | 4.7% | 4.7% | 5.7% |
| AI agent or assistant (project type) | 1.2% | 23.0% | +21.8 | 1.5% | 16.6% | 1.0% | 6.3% |

| Write-ups counted | All projects P1: 28,202 | All projects P2: 4,235 | Winners only P1: 6,989 | Winners only P2: 429 | AI-mentioning hackathons excluded P1: 24,293 | AI-mentioning hackathons excluded P2: 1,051 |
|---|---|---|---|---|---|---|

## "Challenges we ran into": words that rose and fell

Sections under the template heading "Challenges we ran into" with at least 40 words: 10,907 in P1, 2,676 in P2. Only the first 40 words of each are used, so sections are the same length in both windows. Terms are words and two-word terms without stopwords (`topics.yaml`) in at least 30 sections; 1,570 were scored. Ranking: weighted log-odds ratio with an informative Dirichlet prior (Monroe, Colaresi and Quinn 2008; prior strength 500), on the share of sections containing the term. A word is shown as a two-word term when that term accounts for at least half its uses. Table: `data/challenge_terms.csv`; chart: `charts/challenge_terms_*`.

### More frequent in P2

| Term | P1 share of sections | P2 share of sections | z |
|---|---:|---:|---:|
| ai | 1.45% | 17.71% | +28.1 |
| real | 1.85% | 13.90% | +23.4 |
| biggest | 6.78% | 19.02% | +19.0 |
| hardest | 0.83% | 8.59% | +18.7 |
| designing | 1.57% | 8.78% | +16.9 |
| keeping | 0.50% | 6.73% | +16.7 |
| ensuring | 0.39% | 5.68% | +15.3 |
| required | 1.98% | 8.59% | +15.3 |
| balancing | 0.14% | 5.64% | +14.4 |
| agent | 0.04% | 7.77% | +14.2 |
| handling | 0.58% | 5.23% | +14.2 |
| feel | 0.32% | 4.19% | +13.0 |

### Less frequent in P2

| Term | P1 share of sections | P2 share of sections | z |
|---|---:|---:|---:|
| time | 25.39% | 11.92% | -14.8 |
| learning | 8.37% | 2.47% | -9.7 |
| difficult | 8.96% | 2.95% | -9.6 |
| faced | 8.52% | 2.99% | -9.0 |
| challenging | 5.49% | 1.16% | -8.5 |
| wanted | 6.34% | 1.83% | -8.4 |
| website | 4.50% | 0.60% | -8.2 |
| learn | 4.48% | 0.60% | -8.2 |
| working | 7.50% | 2.84% | -8.1 |
| create | 4.92% | 1.08% | -7.9 |
| due | 5.21% | 1.31% | -7.9 |
| front end | 3.12% | 0.11% | -7.2 |

## Context (external, not derived from this dataset)

Devpost's AI Trends Report 2026 (https://info.devpost.com/guides/ai-trends-report) reports that 1 in 4 community hackathon submissions and 1 in 10 enterprise submissions are now agents, and that enterprise AI hackathons grew 83% year over year.

## Limitations

- Built-with tags are self-reported by participants; absence of a tag does not mean absence of the technology.
- Devpost only: hackathons run on other platforms (MLH-only events, Luma, company sites) are not included.
- The hackathon mix shifts over time (more sponsor-run, online and AI-themed events in P2); the bias-control cut addresses only the AI-sponsor part of that shift.
- P1 comes mainly from the Hugging Face snapshot `alvanlii/devpost-hackathon-projects` (last updated January 2025, no licence declared). Its `prize` field is per project, not per hackathon; 394 P1 projects submitted to several hackathons had prizes re-attributed from their live project pages (392 succeeded, 2 kept the HF value).
- P2 winners are undercounted where winners were not yet announced: 86.2% of P2 hackathons with projects had announced winners when the listing was fetched.
- P2 project coverage: 3.2% of gallery project URLs were parsed (see Data).
- 20.3% of tag rows have no entry in `aliases.yaml` and are grouped only by punctuation-insensitive spelling; the top 300 are listed in `unmapped_tags.csv`.
- Projects whose URL appears in both windows are counted once, in P2 (5 such URLs).
- Topics come from keyword rules (`topics.yaml`), not from reading each write-up. They favour precision: a project whose opening does not name its subject at least twice gets no topic.
- Winner lift in P2 rests on the winners in the crawled sample; most P2 technologies have wide intervals.
- Devpost's Terms of Service (Section 4) prohibit automated scraping of the site; the P2 data was scraped at the repository owner's direction (see README).
