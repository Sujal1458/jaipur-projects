# Jaipur development projects tracker

Live dashboard: https://sujal1458.github.io/jaipur-projects

Tracks 21 public projects in Jaipur (metro, roads, flyovers, ring road, railway stations, airport, malls) with cost, timeline, status, delays and a source link for every row.

## Files
- `index.html` + `projects.js`: the dashboard (plain HTML/SVG, no build step)
- `projects.csv`: the data, one row per project with its source URL
- `changes.md`: what changed in each weekly refresh
- `Jaipur Projects Tracker - How I Built It.pdf`: write-up with screenshots

## Refresh
Edit `projects.csv`, then rebuild `projects.js`:

```
python3 -c "import pandas as pd,json;d=pd.read_csv('projects.csv',dtype=str).fillna('');open('projects.js','w').write('window.PROJ='+json.dumps({'rows':d.to_dict(orient='records'),'checked':'YYYY-MM-DD'},ensure_ascii=False)+';')"
```

Data is refreshed every Monday.
