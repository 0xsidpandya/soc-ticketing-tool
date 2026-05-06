from __future__ import annotations

from html import escape
from typing import Any

APP_COLORS = {
    "primary": "#b7c9d6",
    "section": "#e6cbb3",
    "neutral": "#d9d9d9",
    "border": "#c5c5c5",
    "background": "#f5f7fa",
}


def _v(data: dict[str, Any], key: str, default: str = "-") -> str:
    value = data.get(key, default)
    if value is None or str(value).strip() == "":
        return default
    return escape(str(value))


def _row(label: str, value: str) -> str:
    return (
        "<tr>"
        f"<td style='width:34%;padding:8px 10px;border:1px solid {APP_COLORS['border']};"
        f"background:{APP_COLORS['neutral']};font-weight:600'>{escape(label)}</td>"
        f"<td style='padding:8px 10px;border:1px solid {APP_COLORS['border']}'>{value}</td>"
        "</tr>"
    )


def render_initial_email(incident: dict[str, Any]) -> str:
    """Render the SOC notification email without changing the legacy section order."""
    if incident.get("legacy_raw_html"):
        return str(incident["legacy_raw_html"])

    title = _v(incident, "alert_title", "SOC Alert Notification")
    return f"""
<html>
<head>
  <meta http-equiv="Content-Type" content="text/html; charset=utf-8">
</head>
<body style="margin:0;padding:0;background:{APP_COLORS['background']};font-family:Calibri,Arial,sans-serif;color:#1f2933">
  <table width="100%" cellpadding="0" cellspacing="0" style="background:{APP_COLORS['background']};padding:18px 0">
    <tr>
      <td align="center">
        <table width="760" cellpadding="0" cellspacing="0" style="background:#ffffff;border:1px solid {APP_COLORS['border']};border-collapse:collapse">
          <tr>
            <td style="padding:12px 16px;background:{APP_COLORS['primary']};font-size:18px;font-weight:700">Alert Title</td>
          </tr>
          <tr>
            <td style="padding:14px 16px;font-size:15px">{title}</td>
          </tr>
          <tr>
            <td style="padding:10px 16px;background:{APP_COLORS['section']};font-weight:700">Alert Summary</td>
          </tr>
          <tr>
            <td style="padding:14px 16px;line-height:1.45">
              A SOC alert has been observed and requires validation by the asset or application owner.
              Please review the details below and confirm whether the activity is approved, expected, or requires containment.
            </td>
          </tr>
          <tr>
            <td style="padding:10px 16px;background:{APP_COLORS['section']};font-weight:700">Main Grid</td>
          </tr>
          <tr>
            <td style="padding:0 16px 14px 16px">
              <table width="100%" cellpadding="0" cellspacing="0" style="border-collapse:collapse">
                {_row("Incident ID", _v(incident, "incident_id"))}
                {_row("Alert ID", _v(incident, "alert_id"))}
                {_row("Alert Time", _v(incident, "alert_time"))}
                {_row("Alert Detected", _v(incident, "alert_detected"))}
                {_row("Alert Source", _v(incident, "alert_source"))}
                {_row("Affected Asset", _v(incident, "affected_asset"))}
                {_row("Source IP", _v(incident, "source_ip"))}
                {_row("Destination IP", _v(incident, "destination_ip"))}
                {_row("Severity", _v(incident, "severity"))}
                {_row("Risk Score", _v(incident, "risk_score"))}
                {_row("MITRE Tactic", _v(incident, "mitre_tactic"))}
                {_row("MITRE Technique", _v(incident, "mitre_technique"))}
              </table>
            </td>
          </tr>
          <tr>
            <td style="padding:10px 16px;background:{APP_COLORS['section']};font-weight:700">Analysis</td>
          </tr>
          <tr>
            <td style="padding:14px 16px;line-height:1.45">{_v(incident, "analysis", _v(incident, "remarks", "-"))}</td>
          </tr>
          <tr>
            <td style="padding:10px 16px;background:{APP_COLORS['section']};font-weight:700">Activity Pattern Indicates</td>
          </tr>
          <tr>
            <td style="padding:14px 16px;line-height:1.45">{_v(incident, "activity_pattern", "Pattern requires business validation from the asset owner.")}</td>
          </tr>
          <tr>
            <td style="padding:10px 16px;background:{APP_COLORS['section']};font-weight:700">Previous Occurrence</td>
          </tr>
          <tr>
            <td style="padding:14px 16px;line-height:1.45">{_v(incident, "previous_occurrence", "No previous occurrence has been confirmed in the current tracker context.")}</td>
          </tr>
          <tr>
            <td style="padding:10px 16px;background:{APP_COLORS['section']};font-weight:700">Threat Intel</td>
          </tr>
          <tr>
            <td style="padding:14px 16px;line-height:1.45">{_v(incident, "threat_intel", "No additional threat-intelligence enrichment has been added for this alert.")}</td>
          </tr>
          <tr>
            <td style="padding:10px 16px;background:{APP_COLORS['section']};font-weight:700">Recommendations</td>
          </tr>
          <tr>
            <td style="padding:14px 16px;line-height:1.45">
              {_v(incident, "recommendations", "Please validate the activity, confirm approval status, and share any containment or remediation steps completed.")}
            </td>
          </tr>
          <tr>
            <td style="padding:14px 16px;border-top:1px solid {APP_COLORS['border']}">
              Thanks &amp; Regards,<br>SOC
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>
"""


def render_followup_email(incident: dict[str, Any], comment: str = "") -> str:
    return f"""
<html><body style="font-family:Calibri,Arial,sans-serif;color:#1f2933">
<p>Hello,</p>
<p>This is a follow-up for incident <b>{_v(incident, "incident_id")}</b>: {_v(incident, "alert_title")}</p>
<p>We are awaiting your confirmation or response to proceed with closure or additional action.</p>
<p>{escape(comment) if comment else ""}</p>
<p>Thanks &amp; Regards,<br>SOC</p>
</body></html>
"""


def render_closure_email(incident: dict[str, Any], closure_comments: str = "") -> str:
    return f"""
<html><body style="font-family:Calibri,Arial,sans-serif;color:#1f2933">
<p>Hello,</p>
<p>The following SOC incident has been marked closed.</p>
<table cellpadding="0" cellspacing="0" style="border-collapse:collapse;width:720px">
{_row("Incident ID", _v(incident, "incident_id"))}
{_row("Alert Title", _v(incident, "alert_title"))}
{_row("Severity", _v(incident, "severity"))}
{_row("Alert Detected", _v(incident, "alert_detected"))}
{_row("Closure Date", _v(incident, "closure_date"))}
{_row("MTTResolve Hours", _v(incident, "mttresolve_hours"))}
</table>
<p><b>Closure Summary:</b><br>{escape(closure_comments) if closure_comments else _v(incident, "closure_comments")}</p>
<p>Thanks &amp; Regards,<br>SOC</p>
</body></html>
"""
