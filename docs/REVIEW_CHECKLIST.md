# Review Checklist

## Functional Review

- Create a new incident and verify the next ID is sequential.
- Confirm raw alert time conversion, for example `May 4, 2026 @ 16:49:43.465` to `04 May 2026 16:49`.
- Confirm `AlertDetected = AlertTime`.
- Confirm `EmailSentTime = AcknowledgeTime`.
- Check MTTA, MTTResponse, MTTResolve, and AgingDays calculations.
- Validate SLA status for Critical, High, Medium, and Low incidents.
- Send a manual follow-up and confirm count, last follow-up time, and timeline entry.
- Record a client response and confirm MTTResponse and queue removal.
- Close an incident and confirm closure date, MTTResolve, status, and timeline entry.
- Run historical migration on a copy of the tracker and verify report counts.
- Export filtered incidents, SLA reports, and timeline reports.

## Data Safety Review

- Confirm `soc_incidents.db` is not committed.
- Confirm tracker workbooks and generated exports are not committed.
- Review migration output for unmapped columns.
- Verify no client-specific secrets or credentials are present in source files.

## UI Review

- Review pages at `http://127.0.0.1:8502`.
- Check Dashboard, Open Incident, Close Incident, Incident Tracker, Incident Explorer, SLA Monitor, Follow-up Queue, Reports & Export, and Settings.
- Confirm sidebar navigation is compact and usable.
- Confirm tables are searchable/filterable where expected.

## Pre-Deployment Review

- Run `python -m compileall .`.
- Install dependencies with `python -m pip install -r requirements.txt`.
- Start the app with `streamlit run app.py --server.port 8502`.
- For hosted deployment, add authentication/RBAC before using real SOC data.
