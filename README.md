# Reflected XSS Scanner (Python)

A lightweight reflected XSS scanner that injects context-aware payloads, sends HTTP requests, detects reflections via substring matching, and generates both terminal and HTML reports.

This project meets all hard requirements:
- Python implementation  
- PayloadGenerator with multiple contexts  
- Reflection detection  
- GET & POST support  
- HTML/terminal output  
- 3+ injection contexts including attribute-name  

## Features
- Context-based payloads (text, attr-value, attr-name)
- Unique marker generation
- Substring-based reflection detection
- HTML & terminal reporting

## Installation
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## Run Scanner
```
python scanner.py --url "http://example.com/search" --params q,page --method GET
python scanner.py --url "http://example.com/submit" --params name,message --method POST
python scanner.py --url "http://example.com/api" --params query --method POST --json
```

## Output
Report generated as:
```
report.html
```

## How Payload Generation Works
PayloadGenerator generates a unique marker and inserts it into payload templates for:
- text
- attr-value
- attr-name

## Reflection Detection
Simple substring match:
```
if marker in response.text:
    reflection found
```

## Optional Local Testing
Start test server:
```
python vuln_app.py
```
Scan:
```
python scanner.py --url "http://127.0.0.1:5000/test" --params q --method GET
```

## Design Choices
- Simple structure
- Marker-based detection
- No unnecessary complexity

## Time Spent
Total time spent on this assignment: **7-8 hours** including coding, testing with the local vulnerable app, and writing the documentation.

## Context-wise Payload Logic 
The PayloadGenerator selects payloads based on where the input lands in the HTML page.

- **text context:** payload is injected directly inside text, so it uses a simple script tag.
- **attr-value context:** payload breaks out of quotes, then injects JavaScript.
- **attr-name context:** payload breaks the attribute name and adds an event handler like onmouseover.

Each payload contains a unique marker so the scanner can track reflections.

### 4. View the report
Open the generated `report.html` file to see the reflections.
