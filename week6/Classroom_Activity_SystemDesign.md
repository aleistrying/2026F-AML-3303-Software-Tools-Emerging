# Week 6 classroom activity: data pipeline for an online retailer

Scenario: the retailer needs (1) daily sales reports for finance and operations, (2) real-time
inventory updates on the website, and (3) personalised product recommendations.

## Which flows are batch and which are near-real-time

| Need | Mode | Why |
|---|---|---|
| Daily sales reports | Batch (nightly) | Humans read them once a day; correctness and completeness matter more than seconds. |
| Inventory updates | Streaming / near-real-time | A customer must not buy something that sold out a second ago. |
| Recommendations | Both: batch to train, streaming to refresh | The model learns from months of history, but the latest clicks and purchases should shape what it shows now. |

## Architecture

```
 Orders DB ─┐                                   ┌─▶ Warehouse (clean tables) ─▶ Daily sales report
 Web events ┼─▶ Raw zone (data lake, as-is) ─▶ ETL ─┤
 Inventory ─┘        │                              └─▶ Feature store ─▶ Recommendation model
        └─ events ─▶ Stream (Kafka) ─▶ Inventory service / cache ─▶ Website
                          └─────────▶ also lands in the raw zone
```

- **Where raw data is kept:** an object-storage data lake (for example S3), unchanged and append-only.
  If a cleaning rule turns out to be wrong, we can replay from raw. It is cheap and keeps history.
- **Where clean, structured data belongs:** a warehouse (or SQL database) with typed tables
  (orders, customers, products). Finance queries this, not the raw files. Bad rows go to a quarantine
  table with a reason, as in the mini ETL lab.
- **Mixing batch and streaming:** the same events feed both paths. The stream keeps the inventory
  count current within seconds; a nightly batch job rebuilds the reports from the full, validated
  history. If the two disagree, the batch result is the one finance trusts.
- **AI needs history plus increments:** train the recommender on the full historical tables, then
  load only new or changed rows each day (watermark + upsert, as in the lab) and refresh features.
  Retrain on a schedule and monitor for drift.
- **Governance:** redact PII (phones, emails) before data reaches dashboards or models, and log every
  pipeline run (rows in, loaded, rejected).
