# SOC Ticketing Tool

Lightweight multi-analyst SOC Incident Lifecycle Management Platform built with Python, Streamlit, SQLite, Pandas, OpenPyXL, and Plotly.

## What It Does

- Incident creation and tracking
- Sequential incident IDs in `PRJ-007-INC-001` format
- SLA monitoring using severity-based acknowledgement targets
- Follow-up queue and client-response tracking
- Communication timeline reconstruction and live updates
- Historical migration from the legacy Excel tracker
- Incident explorer with search, filters, pagination, quick actions, and exports
- SOC dashboard analytics with Plotly charts
- Closure workflow with MTTResolve calculation and closure email generation

## Tech Stack

- Frontend: Streamlit
- Backend: Python
- Database: SQLite
- Data: Pandas
- Excel: OpenPyXL
- Charts: Plotly

## Local Setup

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py --server.port 8502
```

Open:

```text
http://127.0.0.1:8502
```

## Database

The app creates `soc_incidents.db` locally. This file is intentionally ignored by Git because it can contain sensitive incident, asset, IP, analyst, and tracker-derived data.

Use Excel only for migration, reporting, and exports. SQLite remains the source of truth.

## Historical Migration

Open the `Settings` page and use the Historical Migration section.

Default expected sheet:

```text
Email Activity Tracker
```

Legacy rules preserved:

```python
AlertDetected = AlertTime
EmailSentTime = AcknowledgeTime
```

## Deployment Notes

GitHub is used for source control. To run the Streamlit app online, deploy the GitHub repo to a Streamlit-capable host such as Streamlit Community Cloud, Render, Railway, Azure App Service, or an internal VM.

For Streamlit Community Cloud:

1. Push this repo to GitHub as `soc-ticketing-tool`.
2. In Streamlit Community Cloud, create a new app from the repo.
3. Set the main file path to `app.py`.
4. Do not upload production `soc_incidents.db` to GitHub.
5. Migrate or initialize data after deployment in the target environment.

## Security Notes

- Do not commit `soc_incidents.db`.
- Do not commit exported reports.
- Do not commit client tracker workbooks.
- Treat imported `RawHTML`, IPs, hostnames, usernames, remarks, and timelines as sensitive.
- Add authentication/RBAC before hosting outside a trusted network.
