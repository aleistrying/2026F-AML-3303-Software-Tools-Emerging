# AML 3303 — Assessment 3

## Predicting Airbnb Listing Prices with MLflow and AWS S3

## Project overview

StayWise, a vacation rental platform, wants a model that suggests a nightly price for a new listing from its location, room type, reviews and availability. This project builds a reproducible pipeline that:

1. reads the raw listings CSV from **AWS S3** with boto3,
2. cleans it, handles price outliers and engineers features,
3. trains and compares four regression models,
4. tracks every run (parameters, metrics, plot, model) in **MLflow**,
5. registers the best model in the **MLflow Model Registry** and loads it back to price a new listing.

## Dataset

New York City Airbnb 2019 (`AB_NYC_2019_data.csv`): 48,895 listings, 16 columns. Target: `price` (USD per night). The CSV itself is not committed (it is git-ignored); it lives in S3.

Raw data issues found: `reviews_per_month` / `last_review` missing for 10,052 listings (no reviews), a few missing names, 11 listings priced at $0, and extreme prices up to $10,000.

## Setup and how to run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 1. AWS credentials (never stored in the repo)
aws configure                      # IAM user with S3 access

# 2. create a bucket (name must be globally unique) and upload the raw data
aws s3 mb s3://<your-bucket> --region us-east-1
aws s3 cp AB_NYC_2019_data.csv s3://<your-bucket>/airbnb/raw_data/listings.csv

# 3. point the notebook at it
cp .env.example .env               # then edit S3_BUCKET

# 4. run the notebook end to end
jupyter nbconvert --to notebook --execute --inplace airbnb_price_prediction.ipynb

# 5. open the MLflow UI
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

The run for the results below used the bucket `s3://aml3303-a3-ale-905228077/airbnb/raw_data/listings.csv` in `us-east-1`.

![Raw dataset in S3](screenshots/0_s3_raw_data.png)

*The raw CSV (`listings.csv`, 6.8 MB) in the bucket's `airbnb/raw_data/` folder, AWS S3 console.*

## Repository structure

| Path | What it is |
| --- | --- |
| `airbnb_price_prediction.ipynb` | The whole pipeline with outputs: S3 load, cleaning, features, models, MLflow, registry |
| `requirements.txt` | Pinned dependencies |
| `.env.example` | Template for the bucket name (fake values) |
| `.gitignore` | Excludes `.env`, the MLflow database and artifacts, and the CSV |
| `screenshots/` | MLflow UI screenshots used below |
| `AI_USE.md` | Record of how AI tools were used |
| `EXPLAIN.md` | Study notes: likely questions about this work, with plain answers |

## Workflow

```
S3 (raw CSV) -> boto3 -> pandas -> clean + outliers + features -> 80/20 split
   -> Pipeline(one-hot + scaling + model) x 4 models -> MLflow runs
   -> lowest test RMSE -> Model Registry ("airbnb-price-predictor", alias champion)
```

Key steps:

- **Cleaning:** missing `reviews_per_month` set to 0; `last_review` turned into `days_since_last_review` plus a `has_reviews` flag; identifiers and free text (`id`, `host_id`, `host_name`) dropped.
- **Outliers:** listings priced $0 removed and prices above the 99th percentile ($799) removed (485 rows, 1%); `minimum_nights` capped at 30 and `number_of_reviews` at its 99th percentile.
- **Features:** distance to Times Square (km), name length, days since last review; one-hot encoding of borough, neighbourhood and room type; scaling of numeric columns.
- **Target:** the model predicts `log(1 + price)` because price is heavily right-skewed; predictions are converted back to dollars before computing metrics.
- **Split:** 80% train / 20% test, fixed seed 42. All preprocessing sits inside a scikit-learn `Pipeline`, so nothing from the test set leaks into training.

## Results

Test set (9,682 listings), metrics in dollars:

| Model | RMSE | MAE | R² (dollars) |
| --- | ---: | ---: | ---: |
| **Hist. gradient boosting (best)** | **72.86** | **41.86** | **0.512** |
| Random forest | 73.33 | 42.13 | 0.506 |
| Linear regression | 79.09 | 45.30 | 0.425 |
| Ridge (alpha=10) | 79.15 | 45.33 | 0.424 |

Best model registered as **`airbnb-price-predictor`** (version 1, alias `champion`, selected by lowest test RMSE).

## MLflow screenshots

Experiment runs (one run per model, with registered model link on the best one):

![Experiment runs](screenshots/1_experiment_runs.png)

Metric comparison across runs:

![Metric comparison](screenshots/1b_compare_metrics_charts.png)

Best run: metrics and parameters:

![Best run](screenshots/2_best_run_params_metrics.png)

Best run: logged artifacts (model, signature, actual-vs-predicted plot):

![Artifacts](screenshots/3_best_run_artifacts.png)

Model Registry:

![Registry](screenshots/4_model_registry.png)

Registered model versions and alias:

![Registered model](screenshots/5_registered_model_version.png)

## Key insights and observations

- **Tree ensembles beat linear models** (RMSE about $73 vs $79): price depends on location and room type in a non-linear way that a linear model cannot capture. Gradient boosting and random forest are nearly tied; boosting won by a small margin.
- **Ridge did not help linear regression.** With plenty of rows and few features, the plain model is not overfitting, so regularisation changes nothing.
- **Room type and borough drive price.** Median price: entire home $160, private room $70, shared room $45; Manhattan $149 vs Bronx $65.
- **The model explains about half of the variance in dollars (R² 0.51)** and about 65% on the log scale. Much of what sets a price is not in this data (photos, amenities, quality, season), so the remaining error is expected and would need more features, not just a different model.
- **Limits:** one random split (no cross-validation), models were lightly hand-tuned, and 2019 NYC data will not transfer to other cities or years without retraining.

## AI use

See [AI_USE.md](AI_USE.md). The code and write-up were prepared with AI assistance and reviewed by the student.
