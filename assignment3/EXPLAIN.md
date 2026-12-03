# Likely questions and plain answers

**1. Why store the data in S3 and read it with boto3 instead of a local file?**
At StayWise the data lives in S3, so the pipeline reads it from there. That way anyone with access runs the same code on the same data, and nothing depends on a file on my laptop. The bucket name is in `.env`; credentials come from the AWS CLI config, never from the code or the repo.

**2. What did you do about missing values?**
`reviews_per_month` and `last_review` are empty exactly when a listing has no reviews, so I set reviews per month to 0 and made two features: `days_since_last_review` (filled with the largest value plus one for no-review listings) and a `has_reviews` flag. A few missing names were harmless because I only use the name length. The numeric imputer in the pipeline (median) is a safety net.

**3. How did you handle outliers and why that way?**
11 listings cost $0 (impossible) and prices go up to $10,000. I removed $0 and everything above the 99th percentile ($799), which is 485 rows, 1% of the data. I also capped `minimum_nights` at 30 (longer stays are long-term rentals) and reviews at their 99th percentile. The trade-off: the model is not meant for luxury listings above $799.

**4. Why predict log(price)?**
Prices are very right-skewed. A model trained on raw dollars is dominated by a few expensive listings. Training on log(1+price) treats a $50 error on a $100 room like a $500 error on a $1000 one, and it helps linear models most. I convert predictions back to dollars with expm1 before computing metrics, so RMSE and MAE are in dollars.

**5. Why do the preprocessing inside a Pipeline, after the train/test split?**
To avoid data leakage. If I scaled or encoded using the whole dataset, information from the test set would leak into training. In a Pipeline, the encoder and scaler are fitted on the training rows only and then reused on the test rows. It also means the saved model accepts raw columns.

**6. Which models did you compare and why?**
Linear regression as the baseline, Ridge (linear plus a penalty on large coefficients), random forest, and histogram gradient boosting. Two linear and two tree-based, so I can see whether non-linear structure matters. It did: trees were about $6 better on RMSE.

**7. Which metric picked the winner and what do the numbers mean?**
Lowest RMSE on the test set, in dollars. The best model (gradient boosting) has RMSE 72.86 and MAE 41.86: on average its prediction is about $42 off. R² is 0.51 in dollars, so it explains about half of the price variation. RMSE punishes large errors more than MAE, which is why it is bigger.

**8. What does MLflow store for each run and how did you register the model?**
Each run stores parameters (model, seed, hyperparameters, price cap), metrics (RMSE, MAE, R² in dollars and in log), an actual-vs-predicted plot, and the fitted pipeline with its input signature. The runs live in a local SQLite database; I used SQLite because the Model Registry needs a database backend. I took the run with the lowest RMSE, called `mlflow.register_model`, and set the alias `champion` on version 1. Then I loaded it back by alias and priced a sample listing to show it works.

**9. Why is R² only about 0.5? Is the model bad?**
It is a reasonable result for this data. Price depends on things not in the columns: photos, amenities, cleanliness, host quality, season. The data only has location, room type and review counts. To improve it I would add features, not just tune the model.

**10. What would you do next and what are the weaknesses?**
One random split is a noisy estimate, so I would use cross-validation. I only lightly tuned hyperparameters, so I would try a grid or random search logged as nested MLflow runs. The data is NYC 2019, so the model should not be used for other cities or years without retraining. The models are saved with cloudpickle, which should only be loaded from a trusted source.
