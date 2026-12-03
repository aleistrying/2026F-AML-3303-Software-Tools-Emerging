# AI use log — Assessment 3

The course allows AI tools when their use is recorded and the student can explain the work. This is that record.

## How the work was done

I read the assignment instructions, the data dictionary and the course material on MLflow and S3, decided what the submission had to cover, and directed the work step by step. I used Claude Code (Anthropic) as an assistant to write and run the code. I reviewed every command it ran and every piece of code and text it produced, and checked the results against the assignment requirements before submitting.

| Tool | What it was used for |
| --- | --- |
| Claude Code | Writing the notebook code (S3 load, cleaning, features, model comparison, MLflow logging, model registry), running it end to end, capturing the MLflow UI screenshots, and drafting the README text |
| AWS CLI (under my IAM user) | Creating the S3 bucket and uploading the raw CSV to `airbnb/raw_data/`; I then verified the upload myself in the AWS S3 console (screenshot in the README) |

No other AI tool was used. All numbers in the README come from running the notebook.

## One case where the AI was wrong, and how it was caught

The first notebook run crashed when logging the models. In MLflow 3.x the scikit-learn flavor saves models with the `skops` format by default, and it refused to save the pipeline ("The saved sklearn model references untrusted types ... `numpy.dtype`"). The assistant had assumed the default would work. Because the notebook was run end to end, the error surfaced immediately; the fix was `serialization_format="cloudpickle"` in `log_model`. A second error in the same run: the one-hot encoder produced a sparse matrix, which the gradient boosting model rejects ("Sparse data was passed ... dense data is required"); the fix was `sparse_output=False`.

## Responsibility

I am responsible for this submission and can explain each step of the pipeline and the modelling choices.
