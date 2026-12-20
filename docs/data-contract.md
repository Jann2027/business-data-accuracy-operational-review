# Data Contract

## Customers

`customer_id` is the business key. `segment`, `region`, `signup_date` and `status` support reporting and validation.

## Invoices

`record_id` is the immutable technical key. `invoice_id` is the business identifier and may be flagged when duplicated. Each invoice references a customer and contains dates, amount, currency, status and product category.

## Payments

Each payment references an invoice `record_id`. Reconciliation compares the invoice amount with aggregated payments to a tolerance of £0.01.

## AI labels

Each prediction contains a label, confidence and short explanation. Reference labels remain separate so evaluation cannot silently overwrite source predictions.

