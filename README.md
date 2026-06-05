# Day 14 — Automated Health Intelligence Pipeline

## Problem statement
Eliminate 4 hours of weekly manual health data work by building a
pipeline that fetches, processes and reports automatically.

## What it does
One command: python3 src/run_pipeline.py
- Pulls live data from WHO Global Health Observatory API
- Fetches 4 indicators: Life Expectancy, Healthy Life Expectancy,
  Under-5 Mortality, Alcohol Consumption Per Capita
- Cleans and processes automatically
- Generates comparison charts
- Produces a formatted PDF report
- Complete in under 60 seconds

## Architecture
Ingestion (WHO API) → Processing (Pandas) → Charts (Matplotlib) → Report (ReportLab)

## Key insights from WHO data
- Countries analysed: 80
- Highest life expectancy: Japan — 84.5 years
- Lowest life expectancy: Lesotho — 51.1 years
- Inequality gap: 33.4 years between highest and lowest
- Sub-Saharan Africa occupies the entire bottom 10

## Business value
- Replaces 4 hours of weekly manual analyst work
- Consistent — same process every run, no human error
- Scalable — add new WHO indicators with one line of code
- Dated reports archived automatically in reports/ folder

## Relevant to
NHS Digital · IQVIA · Optum · Any organisation requiring automated health reporting

## Tools
Python · Requests · Pandas · Matplotlib · ReportLab · WHO GHO API

