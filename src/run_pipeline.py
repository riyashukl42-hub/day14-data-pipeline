#!/usr/bin/env python3
"""
Day 14 — Automated Health Intelligence Pipeline
Run: python3 src/run_pipeline.py
Output: reports/health_intelligence_report_YYYYMMDD.pdf
"""
import os, sys
os.chdir(os.path.expanduser('~/Desktop/DataAnalystJourney/day14-data-pipeline'))
sys.path.insert(0, 'src')

import requests, pandas as pd, numpy as np
import matplotlib, matplotlib.pyplot as plt
matplotlib.use('Agg')
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

BASE_URL = "https://ghoapi.azureedge.net/api/"

def fetch_who_data(indicator_code, top=1000):
    url = f"{BASE_URL}{indicator_code}?$top={top}"
    try:
        r = requests.get(url, timeout=30)
        r.raise_for_status()
        data = r.json()
        if 'value' not in data:
            return None
        return pd.DataFrame(data['value'])
    except Exception as e:
        print(f"Error fetching {indicator_code}: {e}")
        return None

def run():
    print(f"Pipeline started: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    os.makedirs('charts', exist_ok=True)
    os.makedirs('reports', exist_ok=True)

    # Fetch data
    le_raw = fetch_who_data('WHOSIS_000001', 1000)
    if le_raw is None:
        print("FAILED: Could not fetch data")
        return

    le = le_raw[(le_raw['Dim1']=='SEX_BTSX') & (le_raw['TimeDim']>=2015)]
    le = le[['SpatialDim','TimeDim','NumericValue']].copy()
    le.columns = ['Country','Year','LifeExpectancy']
    le = le.dropna(subset=['LifeExpectancy'])
    le_latest = le.sort_values('Year',ascending=False).groupby('Country').first().reset_index()

    # Generate chart
    fig, axes = plt.subplots(1,2,figsize=(16,6))
    top10 = le_latest.nlargest(10,'LifeExpectancy')
    bot10 = le_latest.nsmallest(10,'LifeExpectancy')
    axes[0].barh(top10['Country'],top10['LifeExpectancy'],color='#2C5F7A',alpha=0.85)
    axes[0].set_title('Top 10 Life Expectancy',fontweight='bold')
    axes[0].invert_yaxis()
    axes[1].barh(bot10['Country'],bot10['LifeExpectancy'],color='#C0392B',alpha=0.85)
    axes[1].set_title('Bottom 10 Life Expectancy',fontweight='bold')
    axes[1].invert_yaxis()
    plt.tight_layout()
    plt.savefig('charts/life_expectancy_comparison.png',dpi=150,bbox_inches='tight')
    plt.close()

    # Generate PDF
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.platypus import (SimpleDocTemplate, Paragraph,
                                     Spacer, Image, HRFlowable)
    from reportlab.lib.enums import TA_CENTER

    report_path = f"reports/health_intelligence_report_{datetime.now().strftime('%Y%m%d')}.pdf"
    doc = SimpleDocTemplate(report_path, pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm)

    styles = getSampleStyleSheet()
    title_s = ParagraphStyle('t', fontSize=20, fontName='Helvetica-Bold',
        textColor=colors.HexColor('#3C3489'), spaceAfter=6, alignment=TA_CENTER)
    body_s  = ParagraphStyle('b', fontSize=10, fontName='Helvetica',
        textColor=colors.HexColor('#2C2C2A'), spaceAfter=5, leading=15)

    story = []
    story.append(Paragraph("Global Health Intelligence Report", title_s))
    story.append(Paragraph(
        f"Generated: {datetime.now().strftime('%d %B %Y %H:%M')} | Source: WHO GHO API",
        ParagraphStyle('s', fontSize=9, alignment=TA_CENTER,
                       textColor=colors.grey, spaceAfter=10)))
    story.append(HRFlowable(width="100%", thickness=2,
        color=colors.HexColor('#3C3489'), spaceAfter=14))

    mean_le = le_latest['LifeExpectancy'].mean()
    top_c   = le_latest.nlargest(1,'LifeExpectancy').iloc[0]
    bot_c   = le_latest.nsmallest(1,'LifeExpectancy').iloc[0]

    for b in [
        f"Global mean life expectancy: {mean_le:.1f} years",
        f"Highest: {top_c['Country']} — {top_c['LifeExpectancy']:.1f} years",
        f"Lowest: {bot_c['Country']} — {bot_c['LifeExpectancy']:.1f} years",
        f"Inequality gap: {top_c['LifeExpectancy']-bot_c['LifeExpectancy']:.1f} years",
    ]:
        story.append(Paragraph(f"• {b}", body_s))

    story.append(Spacer(1, 0.5*cm))
    if os.path.exists('charts/life_expectancy_comparison.png'):
        story.append(Image('charts/life_expectancy_comparison.png',
                           width=16*cm, height=7*cm))

    story.append(HRFlowable(width="100%", thickness=0.5,
        color=colors.grey, spaceAfter=6))
    story.append(Paragraph(
        "Automated pipeline | Day 14 · 15-Day Data Analyst Challenge",
        ParagraphStyle('f', fontSize=8, textColor=colors.grey, alignment=TA_CENTER)))

    doc.build(story)
    print(f"✓ Report saved: {report_path}")
    print(f"Pipeline complete: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

if __name__ == "__main__":
    run()
