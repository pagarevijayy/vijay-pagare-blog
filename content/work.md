+++
description = "Work, engineering impact, and how I think about software — Vijay Pagare."
title = "Work & About"
slug = "work"
editorial = true
+++

## Who I Am

I'm Vijay Pagare — a Senior Fullstack Software Engineer with **{{< years_exp >}} years of experience** building reliable, high-speed software end-to-end: APIs, data boundaries, auth/payment flows, web/mobile clients, and AI-native systems across **healthcare, analytics, and fintech** products. I hold an **M.Tech in Software Engineering from BITS Pilani (CGPA 8.9)**.

## Selected Impact

- Scaled production web platforms serving **2.5M+ monthly users** (**20M+ annual visitors**, **60M+ annual page views**) across global markets
- Led performance overhauls: **First Contentful Paint 4s → <1s**, **Total Blocking Time <50ms**, **90+ Lighthouse Accessibility & Best Practices**, and dashboard **FCP 5s → 1.5s**
- Cut search infrastructure costs by **~65%** by replacing third-party Coveo listing calls with a custom JSON-driven, cache-layered React rendering model
- Eliminated origin **thundering-herd cache-miss spikes** via on-demand Experience Fragment loading and raised shared component test coverage to **90%** (`Jest` / `React Testing Library`)
- Stabilized production SaaS by cutting bugs **~90% in one quarter** (`<5%` bug-to-feature ratio) and shipped **20+ interactive visualizations** (`D3.js`, `Apache ECharts`)
- Built high-scale SME fintech onboarding journeys integrated with **GPay, PayPal, and Xiaomi** serving **600K+ SMEs/month**

## Experience & Impact

### Publicis Sapient (Medtronic) — Senior Experience Engineer
*Dec 2023 – Present · Mumbai (Remote)*
- Leading frontend architecture, cross-system integrations, and delivery for **Medtronic** across **$1.5M+** enterprise digital transformation programs serving **20M+ annual visitors (60M+ page views)**.
- **Architecture & Cost Reduction:** Architected and shipped the migration of global product listing pages from Coveo to a custom JSON-driven, cache-layered React rendering layer with faceted filtering, cutting search service costs by **~65%** with analytics and accessibility parity.
- **Core Web Vitals & Origin Protection:** Cut **FCP from 4s → <1s** and **TBT to <50ms** by eliminating render-blocking assets, loading third-party scripts asynchronously, extracting critical CSS, and re-architecting Experience Fragments to lazy-load on demand—preventing backend thundering-herd spikes.
- **Cross-Vendor Integrations & Compliance:** Delivered **Contact Us v3** (**70K+ annual submissions**, harmonizing live v1/v2/v3, reCAPTCHA, non-REST endpoints), **Eloqua → SFMC** migrations (shared UTF-8 AJAX/JSON request layer, ISO/country-name contract fixes), and compliance-sensitive flows across global corporate pages, Physician Finder (Google Maps API), Reimbursement Platform, Enterprise asset-download portal, Digital Depot, MARC, and OneTrust/Adobe Analytics.
- **Accessibility, Quality & Mentorship:** Engineered **WCAG 2.0 Level AA** compliance (**90+ Lighthouse Accessibility & Best Practices**), raised unit/integration test coverage to **90%** (`Jest`/`RTL`), mentored **3+ FE engineers**, upskilled **5 AEM/backend developers** into React/fullstack contributors, and led technical estimation (**3x Quarterly Excellence Awards**).

### Propellor.ai — Software Engineer (Frontend)
*Aug 2021 – Nov 2023 · Pune (Remote)*
- Architected and scaled core modules for a data unification and analytics SaaS platform; **single-handedly led frontend engineering for 10+ months**, reporting directly to the CEO/CTO.
- Re-architected the core charting engine and dashboard module, cutting **FCP from 5s → 1.5s**.
- Built a **user-action RCA logger**, eliminated RxJS state memory leaks, and reduced production bugs by **~90% within one quarter** (`<5%` bug-to-feature ratio).
- Built **20+ visualizations** (Sankey, Heatmaps, Trees, India/USA Geo Maps) using `Apache ECharts`, `D3.js`, Canvas/SVG, and `AG Grid`, plus **10+ third-party data connectors** (Meta, Google, Shopify, Snapchat), RBAC/tier gating, billing, and export workflows.
- Improved UX fidelity, **doubling average session duration** and lifting demo-to-trial conversion.

### Eragap Ventures — Founder & Product Engineer
*Sep 2020 – Aug 2021 · Mumbai (Remote)*
- Bootstrapped and shipped web SaaS products, content automation tools, and client web platforms end-to-end.
- Built [Ezcreatives](/projects/ezcreatives/) (`Next.js`, `React`, `Tailwind CSS`), a markdown-driven static publishing platform, and custom e-commerce and legal-tech client apps.
- Launched a digital reading/media product reaching **100K+ average monthly impressions** over 6 consecutive months.

### FlexiLoans — Software Engineer
*Jun 2019 – Sep 2020 · Mumbai*
- Built a dynamic JSON-driven SME onboarding and lead-routing platform integrated with **GPay, PayPal, and Xiaomi**, used by **600K+ SMEs/month**.
- Delivered KYC, My Loans, and e-NACH workflows across customer and ops portals; awarded **Spot Award (Employee of the Month)** twice.

> Full recommendations (9 received) and credentials are on [LinkedIn](https://www.linkedin.com/in/pagarevijayy/).

## How I Think

Most performance bottlenecks aren't solved by framework tricks—they come down to understanding how browsers parse, style, lay out, and paint pages, and where network or state boundaries create unnecessary work.

I bring that same systems discipline to **AI-native software**: treating LLMs and multimodal models as reliable infrastructure inside structured, benchmarked pipelines rather than fragile chat wrappers.

## What I Write & Build

*Auto-synced from published articles and featured project records.*

**Selected Writing**
{{< latest_writing limit="6" >}}

**Featured Builds**
{{< featured_projects >}}

## Technical

- **Systems, Security, Backend & Testing:** BFF Architecture, OAuth / `HttpOnly` Session Cookies, CSRF/CORS & AuthZ Boundaries, Python, Flask, Node.js, REST APIs, GraphQL (Strapi), Kong Gateway, Rate Limiting (Token/Leaky Bucket), PostgreSQL (Supabase / RLS & triggers), StoreKit 2 / Play Billing / Razorpay UPI verification, Caching & CDN Strategies, Jest, React Testing Library, Playwright, Puppeteer, Docker, Jenkins, AWS, Vercel, Swift (CoreGraphics), FFmpeg
- **Web, Mobile & Graphics:** TypeScript, JavaScript (ES6+), React, Next.js, Module Federation 2.0 (Webpack 5 / Vite), Expo / React Native, SwiftUI (watchOS / HealthKit), Angular, Redux, Zustand, RxJS, Tailwind CSS, Apache ECharts, D3.js, AG Grid, Three.js, React Three Fiber, GSAP, WCAG 2.0 AA Accessibility (a11y), Core Web Vitals (FCP, LCP, TBT, CLS), Critical Rendering Path Optimization
- **AI & Multimodal Systems:** PyTorch, Hugging Face Transformers, scikit-learn, OpenAI Whisper, Vision-Language Models (SmolVLM, Moondream2, BLIP), LLMs (Ollama / OpenAI), Tesseract OCR, OpenCV, Local-First AI Pipelines & Evaluation Benchmarking

## Education & Honors

- **M.Tech, Software Engineering (Fullstack + Applied AI Systems)** — BITS Pilani (May 2026, **CGPA 8.9/10**)  
  Dissertation: [*AI Content Harness*](/projects/ai-content-harness/) (Local-first multimodal CV & NLP pipeline).
- **B.E. in Computer Engineering** — Rajiv Gandhi Institute of Technology, Mumbai University (May 2019, **CGPA 8.6/10**)
- **Entrepreneurship & Honors:** Co-founded **Luminaire Academy** (2015–2019), scaling an ed-tech venture to **~₹15L ARR** with a 12-member team; **INSPIRE Maharashtra Top 1% Scholar** (Class XII).

## Currently

Building local-first AI workflows, cross-platform fullstack product systems (RunWise), and interactive 3D web apps — and open to **Staff / Senior Fullstack Engineer (Product Systems, Platform)** and **Forward Deployed & Applied AI Engineer** roles as well as select consulting engagements. See [Collaborate](/collaborate/), email [vijay@vijaypagare.in](mailto:vijay@vijaypagare.in), or reach out on [LinkedIn](https://www.linkedin.com/in/pagarevijayy/).

<small class="text-secondary">Positioning & metrics last reviewed: {{< profile_reviewed >}} · Projects and writing auto-sync from repo front matter.</small>
