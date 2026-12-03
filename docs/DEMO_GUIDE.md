# Smart E-Commerce Analytics: Demo Guide

## What this project does

This project turns raw e-commerce data into business insights. MySQL stores and analyzes customers, orders, products, payments, reviews, and browsing activity. Python and Pandas then classify customers with RFM segmentation and generate explainable product recommendations.

## Business questions answered

### Customer analytics

1. Who are the highest-value customers?
2. How often does each customer purchase and how much do they spend?
3. Which customers are prospects, one-time buyers, or repeat buyers?
4. Which customers are inactive or at risk of becoming inactive?
5. What is the observed average customer lifetime value?
6. What is each customer's favorite product category?
7. Which customers have both above-average spending and purchase frequency?

### Product analytics

1. Which products sell the most units?
2. Which products and categories generate the most revenue and gross profit?
3. Which products are frequently purchased together?
4. Which products are losing sales compared with the previous month?
5. Which products receive many views but have poor purchase conversion?

### Customer segmentation

1. How recently did each customer purchase?
2. How frequently did each customer purchase?
3. How much did each customer spend?
4. Should the customer be classified as `VIP`, `Regular`, `Occasional`, or `Inactive`?

### Recommendations

1. What should a customer buy next?
2. Why was each product recommended?
3. Which similar customer's behavior contributed to the recommendation?
4. How many customers may be interested in each recommended product?

## What the one-command demo shows

Run this command from the project folder:

```powershell
.\demo.bat
```

The demo displays:

- the number and total value of customers in each segment;
- the five customers with the highest historical spending;
- five personalized recommendations for customer `C101`;
- a plain-language reason for every recommendation.

The demo reads the password from `.env`, does not reset the database, and does not replace the database result tables. It refreshes only the two CSV files in `reports/`.

## Where the complete analysis lives

- `sql/04_business_analysis.sql` contains the complete customer and product business analysis.
- `src/ecommerce_analytics/rfm.py` calculates RFM scores and customer segments.
- `src/ecommerce_analytics/recommendations.py` creates personalized recommendations.
- `reports/customer_segments.csv` contains the latest segmentation output.
- `reports/recommendations.csv` contains the latest recommendation output.

## A short presentation explanation

> This project demonstrates an end-to-end analytics workflow. MySQL stores normalized e-commerce data and answers customer and product questions using joins, views, CTEs, window functions, and aggregations. Python reads the verified order history, applies RFM segmentation, and creates explainable collaborative-filtering recommendations. The outputs are available both as database tables and CSV reports.
