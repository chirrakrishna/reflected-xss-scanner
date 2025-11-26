# report.py
from datetime import datetime
import html

def generate_html(findings):
    if not findings:
        body = "<p>No reflections found.</p>"
    else:
        rows = ""
        for f in findings:
            snippet = html.escape(str(f.location_hint)[:300]) if f.location_hint else ""
            rows += f"""
            <tr>
              <td>{html.escape(f.param)}</td>
              <td>{html.escape(f.context)}</td>
              <td><pre>{html.escape(f.payload)}</pre></td>
              <td>{html.escape(f.marker)}</td>
              <td>{snippet}</td>
              <td>{html.escape(f.url)}</td>
            </tr>
            """
        body = f"""
        <table border="1" cellpadding="6" cellspacing="0">
          <thead><tr><th>Param</th><th>Context</th><th>Payload</th><th>Marker</th><th>Snippet</th><th>Request URL</th></tr></thead>
          <tbody>{rows}</tbody>
        </table>
        """

    html_page = f"""<!doctype html><html><head><meta charset="utf-8"><title>Scan Report</title></head><body>
    <h1>Reflected XSS Scan Report</h1>
    <p>Generated: {datetime.utcnow().isoformat()}Z</p>
    {body}
    </body></html>"""
    return html_page

def save_html(path, findings):
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(generate_html(findings))
    print(f"Saved {path}")
