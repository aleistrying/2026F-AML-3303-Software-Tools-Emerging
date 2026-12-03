# AI use log — Assessment 3

The course allows AI tools if their use is recorded and the student can explain the work. This file is that record.

## Tools

| Tool | Used for |
| --- | --- |
| Claude Code (Anthropic, Claude Sonnet) | Drafted the notebook code (S3 load, cleaning, features, model comparison, MLflow logging, registry), ran it end to end, captured the MLflow screenshots, drafted README.md and EXPLAIN.md |
| AWS CLI | Created the S3 bucket and uploaded the raw CSV (commands run through the assistant) |

No other AI tool was used. The data, the choice of dataset columns and the final numbers come from running the notebook; nothing was typed in by hand from memory.

## What the AI did not decide

The modelling approach (log target, drop the top 1% of prices, four models compared by test RMSE) was proposed by the assistant and then checked against the assignment text by the student. Anything the student cannot explain is covered in `EXPLAIN.md`.

## One case where the AI was wrong, and how it was caught

The first version of the notebook logged each model with MLflow's default settings and the first notebook run crashed. In MLflow 3.x the scikit-learn flavor saves models with the `skops` format by default, and it refused to save our pipeline: "The saved sklearn model references untrusted types ... `numpy.dtype`". The assistant had assumed the default would just work. The error was caught because the notebook was executed end to end instead of only being written; the fix was to pass `serialization_format="cloudpickle"` to `log_model`. In the same run a second mistake appeared: the one-hot encoder returned a sparse matrix, which the gradient boosting model rejects ("Sparse data was passed ... dense data is required"); the fix was `sparse_output=False`. Both were found by running the code and reading the error, not by reading the code.

## Review

The student is responsible for this submission. Before submitting, the student reviews the notebook, README and EXPLAIN.md, and can explain each step (see EXPLAIN.md).
