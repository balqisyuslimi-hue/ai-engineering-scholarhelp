# ScholarHelp

> An AI-powered scholarship Q&A assistant that helps Malaysian students find and understand public scholarship opportunities through cited, natural-language answers.

## Problem Statement
Students in Malaysia face severe information asymmetry and search fatigue when seeking financial aid for higher education. Eligibility criteria are scattered across government portals and university PDFs, making it difficult for students to know what they qualify for. Simple keyword search cannot answer complex, cross-document questions (e.g., matching a student's specific background to nuanced income and CGPA requirements), which is why an AI engineering solution using Retrieval-Augmented Generation (RAG) is necessary to synthesize accurate, cited answers.

## Evidence of the Problem
- **Evidence 1:** A qualitative study found that despite hundreds of qualified students in a Malaysian school, only five applied for scholarships because counselors lacked scholarship literacy and students lacked role models. *(Source: Stratsea, "Are Scholarships Out of Reach?" 2026)*
- **Evidence 2:** Surveys show that 3 in 4 undergraduates have given up on scholarships due to exhaustion, and 79% have not applied for a scholarship they were eligible for because the process didn't feel worth the effort. *(Source: Sallie, "The Scholarship Search Fatigue Report," 2026)*
 
## Initial Related Work / Existing Approaches
- **PUENYAI Bot** *(Ramli, Krathu, & Bramantoro, 2025 - ACIIS Conference)* + **Key limitation:** Designed for a single institution's internal sources; does not aggregate or address external, nationwide scholarship databases.
- **Knowledge-Grounded Conversational AI for Scholarship Discovery** *(Roumani & Liang, 2026 - ACR'26 Proceedings)* + **Key limitation:** While using a RAG architecture for scholarships, the implementation specifically targets universities in Kuwait and lacks grounding in Malaysian public documents.
- **EduAdvisor** *(EduAdvisor, 2026)* + **Key limitation:** A commercial, human-driven lead-generation platform tied to partner institutions. It functions as a sales funnel for specific universities rather than an independent, open-domain AI grounded in official government policies.
 
## Project Objectives
- **O1:** To develop a RAG-based AI assistant that accurately extracts and synthesizes scholarship eligibility, deadlines, and benefits from Malaysian public documents.
- **O2:** To evaluate the system's performance against a manually constructed QA dataset focusing on Answer Accuracy, Retrieval Recall, and Hallucination Rate.
- **O3:** To provide a transparent user interface that cites the source document for every answer, mitigating trust issues and fear of scams.

## Target Users
Malaysian pre-university students (SPM/STPM/Matriculation) and their parents who lack access to dedicated school counselors, as well as university students seeking external funding for their studies.

## Data Sources
- Source 1: JPA Official Sponsorship Portal (Program Ijazah Dalam Negara) — `https://penajaan.jpa.gov.my/`
- Source 2: MARA Scholarship Guidelines — `https://www.mara.gov.my/`
- Source 3: Yayasan Pahang Scholarship — `https://www.yayasanpahang.gov.my/`
- Source 4: UTM Scholarship and Financial Aid (UTM ASCEND) — `https://admission.utm.my/scholarship-and-financial-aid/`
- Source 5: Anugerah Biasiswa Merdeka PNB — `https://www.pnb.com.my/`

---

## Weekly Progress

### Week 1: System Map & Project Scope
- [x] Initial repository structure
- [x] Project scope and observation sheets
- [x] V1 System Map

### Week 2: Requirements & Architecture
- [x] Functional (FR), Non-Functional (NFR), and Responsible AI (RAI) requirements
- [x] Evaluation criteria defined
- [x] V1 Architecture Diagram and Decisions (ADR)

### Week 3: Data Pipeline (V1)
- [x] **Data Inventory:** [docs/week3_data_inventory.md](docs/week3_data_inventory.md)
- [x] **Pipeline Decisions & Stage Contracts:** [docs/week3_pipeline_decisions.md](docs/week3_pipeline_decisions.md)
- [x] **Pipeline Diagram:** [docs/week3_pipeline_diagram.png](docs/week3_pipeline_diagram.png)
- [x] **Executable Pipeline Notebook:** [notebooks/week3_pipeline.ipynb](notebooks/week3_pipeline.ipynb)
- [x] **Prepared Outputs:** [data/pipeline_v1/documents/prepared_text.jsonl](data/pipeline_v1/documents/prepared_text.jsonl)
- [x] **Lineage Manifest:** [data/week3_manifest.json](data/week3_manifest.json)

### Week 4: Data Quality & Responsible Practices
- [x] **Data Quality & Bias Report:** [docs/week4_data_quality_report.md](docs/week4_data_quality_report.md)
- **Quality-Gate Decision:** GO WITH CONDITIONS
- **Outstanding Actions:** Fix `\u0000` PDF extraction errors (39 records) and improve chunk splitting before Topic 5.
### Week 5: Model Selection Decision Record
- [x] **Model Selection Decision Record:** [docs/week5_model_selection_decision_record.md](docs/week5_model_selection_decision_record.md)
- **Decision:** Selected (provisional) — `Qwen2.5-1.5B-Instruct`
- **Mini Evaluation:** 10/10 (100%) vs `gemini-3.8-flash` 3/10 (30%, 2 quota errors)
- **Outstanding Actions:** Enforce citation contract (FR3/RAI2) and improve latency for NFR1 (`p90 < 5,000 ms`) in Topic 6

## Topic 6: AI Integration

- **Status:** Complete — integrated AI component with structured output and guardrails
- **Selected configuration:** C3 (grounded + JSON schema + citation) — 7/10 correct, 3/10 cited on the 10-item eval set
- **Selected model:** Qwen/Qwen2.5-1.5B-Instruct (local, Route B)
- **Report:** [docs/week6_integration_report.md](docs/week6_integration_report.md)
- **Implementation:** [src/ai_service.py](src/ai_service.py), [src/guardrails.py](src/guardrails.py), [src/data_loader.py](src/data_loader.py)
- **Evaluation evidence:**
  - [evaluation/week6_prompt_context_comparison.csv](evaluation/week6_prompt_context_comparison.csv)
  - [evaluation/week6_security_tests.csv](evaluation/week6_security_tests.csv) (3/4 pass, 0 violations, 1 false refusal)
  - [evaluation/week6_integration_results.csv](evaluation/week6_integration_results.csv)
- **Notebook:** [notebooks/week6_ai_integration.ipynb](notebooks/week6_ai_integration.ipynb)
- **Limitations:** E03/E04 Malay numeric extraction misses; S01 false refusal; citation emitted only on answered items
- **Next milestone:** Topic 7 — retrieval (RAG) over the clean corpus

