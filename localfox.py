from flask import Flask, request, render_template_string, redirect, url_for
import requests
from urllib.parse import urljoin, quote

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Mi Navegador Localhost</title>
<style>
body{margin:0;font-family:sans-serif;background:#111;color:#fff}
.barra{background:#000;padding:10px;display:flex;gap:10px;align-items:center;position:sticky;top:0;z-index:999}
.barra input{flex:1;padding:10px;border-radius:20px;border:none;background:#222;color:#fff}
.barra button{padding:10px 20px;border-radius:20px;border:none;background:#00ffff;font-weight:bold;cursor:pointer}
iframe{width:100%;height:calc(100vh - 60px);border:none;background:#fff}
.inicio{padding:40px;text-align:center}
.inicio h1{color:#CCFF00;text-shadow:0 0 10px #CCFF00}
.rapidos a{display:inline-block;margin:10px;padding:15px 25px;background:#1e1e1e;color:#00ffff;border-radius:15px;text-decoration:none}
</style>
</head>
<body>
<form class="barra" action="/ir" method="get">
  <b>🌐 MiBrowser</b>
  <input name="url" placeholder="Escribe una URL o busca... ej: google.com" value="{{ url_actual or '' }}">
  <button>Ir</button>
</form>

{% if url_actual %}
<iframe src="/proxy?url={{ url_actual|urlencode }}"></iframe>
{% else %}
<div class="inicio">
  <h1>Mi Navegador en Python</h1>
  <p>Corre en localhost, todo pasa por tu servidor</p>
  <div class="rapidos">
    <a href="/ir?url=https://example.com">Example.com</a>
    <a href="/ir?url=https://es.wikipedia.org">Wikipedia</a>
    <a href="/ir?url=https://duckduckgo.com">DuckDuckGo</a>
  </div>
</div>
{% endif %}
</body>
</html>
"""

@app.route("/")
def inicio():
    return render_template_string(HTML, url_actual=None)

@app.route("/ir")
def ir():
    url = request.args.get("url", "").strip()
    if not url:
        return redirect("/")
    # si no es URL, busca en DuckDuckGo
    if "." not in url or " " in url:
        url = f"https://duckduckgo.com/?q={quote(url)}"
    elif not url.startswith("http"):
        url = "https://" + url
    return render_template_string(HTML, url_actual=url)

@app.route("/proxy")
def proxy():
    url = request.args.get("url")
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) MiBrowser/1.0"}
        r = requests.get(url, headers=headers, timeout=10)
        contenido = r.text

        # Reescribir enlaces relativos para que sigan pasando por el proxy
        # Esto es básico, no perfecto para sitios como YouTube/Facebook
        contenido = contenido.replace('href="/', f'href="/proxy?url={urljoin(url, "/")}')
        contenido = contenido.replace('src="/', f'src="/proxy?url={urljoin(url, "/")}')
        
        return contenido, r.status_code, {"Content-Type": r.headers.get("Content-Type", "text/html")}
    except Exception as e:
        return f"<h1>Error al cargar</h1><p>{e}</p><p>Algunos sitios como Google, Facebook, YouTube bloquean proxies.</p>"

if __name__ == "__main__":
    print("Navegador en http://localhost:5000")
    app.run(host="127.0.0.1", port=5000, debug=True)
