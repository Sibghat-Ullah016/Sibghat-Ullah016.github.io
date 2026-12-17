/**
 * Portfolio Single Source of Truth
 * --------------------------------
 * To add a new Flagship case study or Systems project later, append a single
 * object to `flagships` or `systems` below — no HTML changes required.
 */
window.PORTFOLIO_DATA = {
  profile: {
    name: "Sibghat Ullah",
    monogram: "SU",
    positioning: "Applied AI/ML & Python Systems Engineer",
    education: "BSIT Student, University of Sargodha",
    location: "Sargodha, Pakistan",
    thesis:
      "Building, auditing, and deploying leakage-free ML and automation systems engineered to survive real-world edge cases on constrained consumer hardware.",
    links: {
      github: "https://github.com/Sibghat-Ullah016",
      liveDemo: "https://fake-job-posting-ytbnh59sshdbksflbjwdba.streamlit.app/",
      // PLACEHOLDERS: Replace these two values before pushing to GitHub Pages.
      linkedin: {
        url: "",
        placeholderLabel: "LinkedIn — [Add your LinkedIn URL in data/projects.js]"
      },
      email: {
        address: "",
        placeholderLabel: "Email — [Add your professional email in data/projects.js]"
      }
    }
  },

  flagships: [
    {
      id: "fake-job-posting",
      badge: "Flagship Case Study #01 · Deployed Production ML",
      title: "Fake Job Posting Detector",
      subtitle: "2-Layer Hybrid ML + Policy Guardrail System",
      summary:
        "End-to-end fraud detection pipeline combining a leakage-free PyTorch MLP classifier with an independent deterministic scam-policy guardrail, packaged as a SHA-256 verified artifact running on CPU.",
      liveDemoUrl: "https://fake-job-posting-ytbnh59sshdbksflbjwdba.streamlit.app/",
      repoUrl: "https://github.com/Sibghat-Ullah016/Fake-Job-Posting",
      releaseTag: "v1.0.0",
      diagram: {
        src: "assets/hybrid_architecture.png",
        width: 3030,
        height: 1590,
        alt: "2-Layer Hybrid Fake Job Posting Detection Architecture showing User Input flowing into Layer 1 Leakage-Free PyTorch MLP and Layer 2 Modern Scam Policy Guardrail, producing a 4-Way Transparent Final System Verdict.",
        caption:
          "Design Principle: Layer 2 never mutates Layer 1 probability — both the ML risk score and triggered policy evidence are surfaced side-by-side."
      },
      metrics: [
        {
          label: "PR-AUC",
          value: "0.9011",
          detail: "Imbalanced fraud precision-recall"
        },
        {
          label: "Fraud F1",
          value: "84.10%",
          detail: "Up from 64.35% baseline (+19.75 pts)",
          highlight: true
        },
        {
          label: "ROC-AUC",
          value: "0.9853",
          detail: "Ranking discrimination"
        },
        {
          label: "CPU Latency",
          value: "~121 ms",
          detail: "Single-posting inference on CPU"
        },
        {
          label: "Artifact Size",
          value: "5.27 MB",
          detail: "SHA-256 verified · GitHub Releases v1.0.0"
        }
      ],
      auditIntro:
        "Headline random-split metrics hide distribution shift. Below is the exact 6-issue generalization, calibration, and robustness audit performed before shipping.",
      auditFindings: [
        {
          id: "01",
          title: "Unseen-Company Decay (StratifiedGroupKFold)",
          metric: "0.6927 PR-AUC · 62.57% F1",
          tone: "caution",
          detail:
            "Grouping splits by company exposes realistic performance decay when evaluating postings from employers never seen during training—reported transparently instead of hidden behind random splits."
        },
        {
          id: "02",
          title: "Strict Nested Cross-Validation",
          metric: "83.81% Fraud F1",
          tone: "verified",
          detail:
            "Verified that preprocessing, feature selection, and threshold tuning remain inside inner folds with zero target or vocabulary leakage."
        },
        {
          id: "03",
          title: "Probability Calibration",
          metric: "Brier 0.0164 · ECE 0.0218",
          tone: "verified",
          detail:
            "Evaluated predicted fraud probabilities against empirical frequencies so risk thresholds reflect genuine posterior likelihoods."
        },
        {
          id: "04",
          title: "Startup Shortcut Invariance",
          metric: "0 / 50 Flips",
          tone: "verified",
          detail:
            "Stress-tested against 50 legitimate early-stage startup job descriptions to confirm the classifier does not lazily penalize missing company logos or short profiles."
        },
        {
          id: "05",
          title: "Layer-2 Modern Scam Policy Guardrail",
          metric: "Solves 2012–2014 EMSCAD OOV Drift",
          tone: "accent",
          detail:
            "Addresses out-of-vocabulary modern scam patterns (upfront fees, crypto rails, Telegram/WhatsApp onboarding) absent from the 2012–2014 EMSCAD corpus without mutating Layer-1 ML probabilities."
        },
        {
          id: "06",
          title: "Reproducible Verified Delivery",
          metric: "5.27 MB · SHA-256 · v1.0.0",
          tone: "verified",
          detail:
            "Shipped as a compact, integrity-checked model artifact fetched from GitHub Releases v1.0.0 for deterministic CPU deployment on constrained hardware."
        }
      ]
    }
  ],

  systems: [
    {
      id: "ai-email-assistant",
      category: "Autonomous Daemon · Reliability Engineering",
      title: "AI Email Assistant",
      repoUrl: "https://github.com/Sibghat-Ullah016/Ai-email-assistant",
      shortSummary:
        "Autonomous Python IMAP/SMTP triage daemon built with RFC-3834 loop prevention, non-destructive mailbox reads, fail-closed Pydantic classification, and prompt-injection guardrails.",
      tags: ["Python", "IMAP / SMTP", "Pydantic", "RFC-3834", "Guardrails"],
      specs: {
        architecture:
          "Event-polling Python mail daemon separating non-destructive message inspection (`BODY.PEEK[]`), schema-validated LLM triage, durable deduplication state, and guarded SMTP reply dispatch.",
        engineeringDecisions: [
          {
            title: "RFC-3834 Auto-Reply Loop Prevention",
            detail:
              "Inspects standard auto-submission headers and mailer signatures before drafting replies to prevent infinite bot-to-bot bounce storms."
          },
          {
            title: "Non-Destructive Mailbox Inspection (BODY.PEEK[])",
            detail:
              "Fetches message bodies via `BODY.PEEK[]` so unread (`\\Seen`) flags remain untouched if parsing, classification, or network calls fail mid-flight."
          },
          {
            title: "Fail-Closed Pydantic Classification",
            detail:
              "Validates every LLM triage output against strict Pydantic schemas; malformed or ambiguous responses halt automated sending rather than leaking raw text."
          },
          {
            title: "Persistent Message-ID Deduplication & 120s Burst Cooldown",
            detail:
              "Persists processed `Message-ID` headers across restarts and enforces a `120s` per-recipient burst cooldown to cap outbound reply frequency."
          },
          {
            title: "Financial & Legal Prompt-Injection Guardrails",
            detail:
              "Blocks automated replies on sensitive financial, billing, or legal directives and isolates untrusted email content from system instructions."
          }
        ]
      }
    },
    {
      id: "docudigest",
      category: "Document Pipeline · Structured CLI",
      title: "DocuDigest",
      repoUrl: "https://github.com/Sibghat-Ullah016/DocuDigest",
      shortSummary:
        "Modular Python PDF ingestion and layout-aware extraction CLI featuring sliding-window chunking and adaptive Gemini summarization exporting structured Markdown and JSON.",
      tags: ["Python", "PDF Parsing", "Sliding Window", "Gemini API", "CLI"],
      specs: {
        architecture:
          "Decoupled CLI pipeline splitting PDF ingestion, layout-aware text extraction, overlapping sliding-window chunking, adaptive Gemini synthesis, and deterministic Markdown/JSON export.",
        engineeringDecisions: [
          {
            title: "Layout-Aware PDF Extraction",
            detail:
              "Preserves reading order and structural boundaries across multi-section documents instead of dumping flat unformatted text streams."
          },
          {
            title: "Sliding-Window Chunking",
            detail:
              "Splits long documents into bounded overlapping windows so context across page and paragraph boundaries is preserved within model limits."
          },
          {
            title: "Adaptive Gemini Summarization",
            detail:
              "Adjusts synthesis passes cleanly across short single-pass documents and long multi-chunk PDFs."
          },
          {
            title: "Dual Structured Outputs (Markdown & JSON)",
            detail:
              "Exports human-readable Markdown alongside machine-consumable JSON for downstream automation workflows."
          }
        ]
      }
    },
    {
      id: "ai-telegram-bot",
      category: "Async Bot · Edge Proxy Bridge",
      title: "AI Telegram Bot",
      repoUrl: "https://github.com/Sibghat-Ullah016/Ai-telegram-bot",
      shortSummary:
        "Asynchronous Gemini Telegram assistant with per-user sliding-window memory, role-gated operational commands, and a Cloudflare Worker reverse-proxy bridge for DPI bypass.",
      tags: ["Python asyncio", "Telegram", "Gemini API", "Cloudflare Workers"],
      specs: {
        architecture:
          "Non-blocking async Telegram bot managing isolated per-user conversation windows, admin-gated operational controls, and an edge Cloudflare Worker reverse-proxy relay.",
        engineeringDecisions: [
          {
            title: "Per-User Sliding-Window Memory",
            detail:
              "Maintains bounded conversational context per chat ID so memory footprint and token cost stay predictable under concurrent usage."
          },
          {
            title: "5 Operational Commands with Admin Access Control",
            detail:
              "Implements `/start`, `/help`, `/status`, `/clear`, and `/stop`, restricting privileged lifecycle control strictly via `ADMIN_USER_ID` verification."
          },
          {
            title: "Cloudflare Worker Reverse-Proxy Bridge",
            detail:
              "Routes Telegram Bot API traffic through a lightweight Cloudflare Worker reverse proxy to maintain reliable connectivity across DPI-restricted networks."
          }
        ]
      }
    }
  ],

  stackGroups: [
    {
      title: "ML & Deep Learning",
      subtitle: "Leakage-free modeling & calibration",
      items: [
        "PyTorch MLP & hybrid neural + rule architectures",
        "scikit-learn pipelines, TF-IDF & structured feature engineering",
        "StratifiedGroupKFold & strict nested cross-validation",
        "Probability calibration audits (Brier score, ECE)",
        "Out-of-vocabulary drift & shortcut invariance testing"
      ]
    },
    {
      title: "Systems & Deployment",
      subtitle: "Lightweight Python services & edge relays",
      items: [
        "Python 3, asyncio, modular CLI & daemon design",
        "IMAP/SMTP protocol handling & Pydantic fail-closed validation",
        "Google Gemini API & structured Markdown/JSON pipelines",
        "Streamlit Cloud, GitHub Pages & Cloudflare Workers",
        "SHA-256 verified artifact distribution via GitHub Releases"
      ]
    },
    {
      title: "Reliability & Audits",
      subtitle: "Surviving messy production edge cases",
      items: [
        "Honest failure-mode reporting over inflated metrics",
        "RFC-3834 auto-reply loop prevention & Message-ID deduplication",
        "Per-recipient cooldowns, admin RBAC & prompt-injection guardrails",
        "Constrained CPU latency & memory budgeting (~121 ms, 5.27 MB)",
        "Zero-bloat, reproducible packaging and security hygiene"
      ]
    }
  ],

  upcoming: [
    {
      name: "LeakGuard",
      status: "In Design / Coming Next",
      description:
        "Silent Price-Hike & Bill Anomaly Auditor — recurring invoice drift detection designed to surface stealth subscription hikes and billing anomalies."
    },
    {
      name: "ScopePrice",
      status: "In Design / Coming Next",
      description:
        "Risk-Adjusted Quote Engine — structured scope-decomposition and uncertainty pricing system for technical freelance and agency proposals."
    }
  ]
};
