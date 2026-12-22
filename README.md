# Zippto Night Owl
- `Zippto_Night_Owl_Report.pdf`: CFO memo and full report
- `sql/`: cleaning and the 12 questions
- `analyze.py`: margins and experiment statistics
- `app.py`: Streamlit dashboard (reads `dashboard_data.parquet`)

Reproduce: put the CSVs and `cost_sheet.json` in `data/`, then
`pip install -r requirements.txt && python run.py && python analyze.py && python report.py`.
Dashboard: `streamlit run app.py`.
