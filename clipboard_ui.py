"""Render browser-local copy controls using an isolated Streamlit component."""
import base64
import streamlit.components.v1 as components

def copy_button(text):
    # Base64 keeps arbitrary draft text out of executable HTML/JS syntax.
    payload = base64.b64encode(text.encode("utf-8")).decode("ascii")
    components.html("""
    <style>
    body{margin:0;font-family:system-ui,sans-serif}
    button{width:100%;min-height:38px;border:1px solid #b9cce0;border-radius:11px;
    background:#fff;color:#142e49;font:600 14px system-ui;cursor:pointer}
    button:hover{border-color:#0a66c2;color:#0a66c2}
    button:focus-visible{outline:2px solid #0a66c2;outline-offset:-3px}
    #status{font-size:11px;color:#305274;margin-top:3px}
    </style>
    <button id="copy" type="button">Copy post</button>
    <div id="status" role="status" aria-live="polite"></div>
    <script>
    const text = new TextDecoder().decode(Uint8Array.from(atob('""" + payload + """'), c => c.charCodeAt(0)));
    document.getElementById('copy').addEventListener('click', async () => {
      const status = document.getElementById('status');
      try {
        if (!navigator.clipboard) throw new Error('Clipboard unavailable');
        await navigator.clipboard.writeText(text);
        status.textContent = 'Copied to clipboard!';
      } catch (_) {
        const field = document.createElement('textarea');
        field.value = text;
        field.style.position = 'fixed';
        field.style.opacity = '0';
        document.body.appendChild(field);
        field.select();
        let copied = false;
        try { copied = document.execCommand('copy'); } catch (_) {}
        field.remove();
        status.textContent = copied ? 'Copied to clipboard!' : 'Copy blocked. Select the draft and press Ctrl+C.';
      }
    });
    </script>
    """, height=78)
