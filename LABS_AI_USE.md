# AI assistance record for the weekly labs

The course allows AI tools as long as their use is recorded and the student can explain the work.

## 2026-12-03: weeks 5, 6 and 8 completed with Claude Code

| Lab | What the AI generated | What Alejandro must review |
|---|---|---|
| Week 5, RAG Campus FAQ chatbot (`week5/`) | Two extra FAQ entries, the executed notebook (FAISS index, 0.40 threshold, Qwen2.5-0.5B answers), written reflection answers | Re-run it, explain each step, and rewrite the reflection in his own words. Note the model's wrong answer on the library question. |
| Week 6, Mini ETL lab (`week6/Data_Eng_Mini_ETL_Lab.ipynb`) | All `# TODO` cells: profiling, standardise, PII redaction, validation and quarantine, SQLite load, run log, watermark upsert, SQL summary | Explain the watermark and upsert logic and why bad rows go to quarantine instead of being deleted. |
| Week 6, system design activity (`week6/Classroom_Activity_SystemDesign.md`) | Short written answer (batch vs streaming, raw vs clean storage) | Check it matches what was discussed in class. |
| Week 8, MLOps and CI/CD (`week8/`, `.github/workflows/ml-ci.yml`) | Workflow based on the provided `ci.yml`, `trainmodel.py` refactored into a `train()` function, a pytest accuracy gate, `requirements.txt` | Confirm the Actions run is green on GitHub; explain what MLflow logs and why CI runs the tests before training. |

Notes:
- Week 5 and week 6 folders were swapped relative to D2L; they were moved to match (Week 5 = RAG, Week 6 = Data Engineering).
- Everything runs locally and free: no paid API and no keys were used.
- The week 3 notebook change was already his own in-progress work and was committed as is.
