# FACTORY STUDIO BRIDGING PLAN
**Objective:** Replace the client-side simulation mode in `tools/tool-factory/ui/index.html` with real manufacturing mode by bridging the UI to `aiToolFactory.js` and `productFactory.js` via `digitallydefined-os-backend/api/index.js`.

---

## 1. Required API Actions (`digitallydefined-os-backend/api/index.js`)
Add two new action handlers to the backend dispatcher:
- `factory.buildTool`
- `factory.manufactureBundle`

---

## 2. Required Request Payloads

### A. For `factory.buildTool` (Single Tool):
```json
{
  "action": "factory.buildTool",
  "prompt": "Create a retirement calculator",
  "category": "calculators"
}
```

### B. For `factory.manufactureBundle` (Full Bundle):
```json
{
  "action": "factory.manufactureBundle",
  "prompt": "Pinterest Affiliate Starter Kit"
}
```

---

## 3. Required Response Payloads

### A. Response for `factory.buildTool`:
```json
{
  "ok": true,
  "success": true,
  "specs": {
    "title": "Create a retirement calculator",
    "category": "calculators"
  },
  "filePath": "/shelf/html-tools/generated/create_a_retirement_calculator.html",
  "downloadUrl": "https://dashboard.digitallydefined.agency/generated/create_a_retirement_calculator.html"
}
```

### B. Response for `factory.manufactureBundle`:
```json
{
  "ok": true,
  "success": true,
  "slug": "pinterest_affiliate_starter_kit",
  "bundlePath": "/shelf/bundles/pinterest_affiliate_starter_kit",
  "assets": {
    "htmlTool": "...",
    "leadMagnet": "...",
    "workbook": "...",
    "landingPage": "...",
    "salesPage": "...",
    "emailSequence": "...",
    "socialContent": "...",
    "productDescription": "...",
    "gumroadListing": "..."
  }
}
```

---

## 4. Required UI Changes (`tools/tool-factory/ui/index.html`)
Replace the simulated `for` loop in `runFactory()` with a real `fetch()` request to the backend:

```javascript
async function runFactory() {
  const prompt = document.getElementById('factory-prompt').value;
  const mode = document.getElementById('factory-mode').value;
  const category = document.getElementById('factory-category').value;
  const consoleOutput = document.getElementById('console-output');
  const consoleStatus = document.getElementById('console-status');

  consoleOutput.innerHTML = `[INFO] Sending request to DigitallyDefined OS Backend...`;
  consoleStatus.textContent = 'Manufacturing (Live)...';

  const action = mode === 'bundle' ? 'factory.manufactureBundle' : 'factory.buildTool';
  
  try {
    const res = await fetch('https://digitallydefined-os-backend.vercel.app/api', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'x-api-key': 'DigitallyDefined-OS-2026'
      },
      body: JSON.stringify({ action, prompt, category })
    });
    
    const data = await res.json();
    if (data.success || data.ok) {
      consoleOutput.innerHTML += `\\n[SUCCESS] Asset successfully manufactured!\\nResult: ${JSON.stringify(data, null, 2)}`;
      consoleStatus.textContent = 'Complete ✓';
    } else {
      consoleOutput.innerHTML += `\\n[ERROR] ${data.error || 'Manufacturing failed'}`;
      consoleStatus.textContent = 'Failed ✗';
    }
  } catch (err) {
    consoleOutput.innerHTML += `\\n[NETWORK ERROR] ${err.message}`;
    consoleStatus.textContent = 'Error ✗';
  }
}
```

---

## 5. Required Dashboard Integration (`digitallydefined-dashboard`)
1. Create `src/pages/FactoryStudioPage.jsx` using the updated UI code above.
2. Mount the page in `App.jsx` under the `/factory` route.
3. Add a "Factory Studio" tab in the dashboard navigation bar.
