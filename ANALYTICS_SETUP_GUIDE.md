# Setup Guide

## Installation

```bash
python analytics_setup.py
```

Creates database and loads 100 customers with 500+ orders.

## Run Queries

```bash
python analytics_run_queries.py
```

Shows 5 sample analytical queries.

## GitHub

```bash
git init
git add .
git commit -m "Add eCommerce Analytics Database"
git remote add origin https://github.com/YOUR_USERNAME/ecommerce-analytics-project2.git
git branch -M main
git push -u origin main
```

## Troubleshooting

**Database not created:** Run `python analytics_setup.py` again

**No data shown:** Make sure you ran setup first

**Python not found:** Install Python from python.org
