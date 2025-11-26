# scanner.py
import argparse
import requests
from payload_generator import PayloadGenerator
from report import save_html

CONTEXTS = ['text', 'attr-value', 'attr-name']  # required >=3 incl. attr-name

class Finding:
    def __init__(self, param, context, payload, marker, url, method, status):
        self.param = param
        self.context = context
        self.payload = payload
        self.marker = marker
        self.url = url
        self.method = method
        self.status = status
        self.location_hint = None  # optional: small snippet or heuristic

def send_request(url, params_dict, target_param, payload, method='GET', json_mode=False, headers=None, cookies=None):
    headers = headers or {}
    cookies = cookies or {}
    params = dict(params_dict)
    params[target_param] = payload

    if method.upper() == 'GET':
        r = requests.get(url, params=params, headers=headers, cookies=cookies, timeout=15)
        return r, r.url
    else:
        if json_mode:
            r = requests.post(url, json=params, headers=headers, cookies=cookies, timeout=15)
        else:
            r = requests.post(url, data=params, headers=headers, cookies=cookies, timeout=15)
        return r, url

def detect_reflection(response_text: str, marker: str) -> bool:
    """Simple substring detection (hard requirement)."""
    return marker in response_text

def scan(url: str, param_names: list, method='GET', json_mode=False, headers=None, cookies=None):
    pg = PayloadGenerator()
    # baseline params (safe defaults) so all other params are present
    params = {p: "test" for p in param_names}
    findings = []

    for param in param_names:
        for context in CONTEXTS:
            marker = pg.make_marker()
            payloads = pg.payloads_for(context, marker=marker)
            for payload in payloads:
                print(f"[+] Testing {param} as {context} with marker {marker}")
                try:
                    res, final_url = send_request(url, params, param, payload, method, json_mode, headers, cookies)
                except Exception as e:
                    print(f"    request error: {e}")
                    continue

                if detect_reflection(res.text, marker):
                    f = Finding(param, context, payload, marker, final_url, method, res.status_code)
                    # lightweight location hint: show small snippet around the first marker
                    idx = res.text.find(marker)
                    if idx != -1:
                        start = max(0, idx-60)
                        end = idx + 60
                        f.location_hint = res.text[start:end]
                    findings.append(f)
                    print("    -> REFLECTED")
                else:
                    print("    -> not reflected")
    return findings

def print_report_terminal(findings):
    if not findings:
        print("No reflections found.")
        return
    print("\nReflections:")
    for f in findings:
        print(f"- param: {f.param} | context: {f.context} | marker: {f.marker} | status: {f.status}")
        if f.location_hint:
            snippet = f.location_hint.replace("\n", "\\n")
            print(f"    snippet: {snippet[:200]}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True, help="Target URL")
    parser.add_argument("--params", required=True, help="Comma-separated parameter names")
    parser.add_argument("--method", choices=['GET','POST'], default='GET')
    parser.add_argument("--json", action='store_true', dest='json_mode', help="Send POST as JSON body")
    parser.add_argument("--headers", help="Optional headers key:val,key2:val2")
    parser.add_argument("--cookies", help="Optional cookies key:val")
    args = parser.parse_args()

    headers = {}
    if args.headers:
        for kv in args.headers.split(','):
            k,v = kv.split(':',1)
            headers[k.strip()] = v.strip()

    cookies = {}
    if args.cookies:
        for kv in args.cookies.split(','):
            k,v = kv.split(':',1)
            cookies[k.strip()] = v.strip()

    params = [p.strip() for p in args.params.split(',') if p.strip()]
    findings = scan(args.url, params, method=args.method, json_mode=args.json_mode, headers=headers, cookies=cookies)
    print_report_terminal(findings)
    save_html("report.html", findings)
    print("Wrote report.html")
