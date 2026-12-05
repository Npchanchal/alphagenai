# CiteAlpha owner reply — GRIL Spec / partner posture v3.1

**Date:** 5 December 2026  
**Entity:** Ocotillo Innovation Private Limited (CiteAlpha)  
**Audience:** Internal (and CloudThat only if Bedrock ops help is needed)  
**Status:** Owner position — locked

## One-line position

**CiteAlpha owns GRIL and GCI.** CloudThat is not building GRIL. Engage them only if AWS/Bedrock quota, Flex, or Batch packaging is blocking our existing extract path (**B2**). There is **no GRIL Pilot SOW** (**B3**).

## Naming

| Term | Meaning |
|---|---|
| **GCI** | Published Guidance Credibility Index — the score customers cite |
| **GRIL** | Relevance layer — track, formula link, Discovery prompts; feeds GCI |

Do not brand the product or the scorer as GRIL.

## What we already run (us)

- Extract → store once → `services/gril.py` → Core/v4 scoring
- Needed GRIL gate default on; extended Direct/Indirect behind `INTELLENS_GRIL_EXTENDED`
- N1–N11 platform work shipped 5 Dec 2026 (see `docs/PLAN_GRIL.md` progress log)
- India ranked; US provisional; listed issuers only
- Bedrock path already in `llm_client` (`INTELLENS_LLM_PROVIDER=bedrock`)

## Bedrock readiness (**B1**)

Job: `python -m app.jobs.extract_model_compare` (sample / run / report). Blocked until Gemini prepaid credit **or** Bedrock request/token quota is available in account `884686184601` (ap-south-1). Detail: `docs/PLAN_WHITESPACE.md` WS5.7. Owner tops up credit or opens AWS Support; then CiteAlpha runs the compare.

## CloudThat — when (and only when) (**B2**)

| In scope for CloudThat | Out of scope |
|---|---|
| Bedrock quota / Service Quotas / Support case | GRIL rules, taxonomy admission |
| Flex / Batch packaging tips inside **our** AWS account | Second classifier or scorer |
| Helping our env hit extract throughput targets | Renaming or re-owning GCI |

## Commercial line (**B3**)

No “GRIL Pilot” SOW. No partner system of record for class or score. Questionnaire framing for extract scale (if needed): `docs/review/CiteAlpha_Response_to_CloudThat_Questionnaire_v3_3.md`.
