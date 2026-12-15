import html
import json
import streamlit.components.v1 as components


def render_mermaid(mermaid_code: str, diagram_id: str, title: str, height: int = 540) -> None:
    """Render a Mermaid diagram in Streamlit with client-side SVG and PNG export buttons."""
    code_json = json.dumps(mermaid_code)
    safe_filename = diagram_id.replace(" ", "_")

    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
      <meta charset="utf-8" />
      <style>
        body {{
          font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
          margin: 0;
          padding: 8px;
          background: #ffffff;
        }}
        .toolbar {{
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 10px;
          padding: 8px 12px;
          background: #f8fafc;
          border: 1px solid #e2e8f0;
          border-radius: 8px;
        }}
        .title {{
          font-weight: 600;
          color: #1e293b;
          font-size: 14px;
        }}
        .actions button {{
          margin-left: 8px;
          padding: 6px 12px;
          font-size: 12px;
          font-weight: 500;
          color: #ffffff;
          background: #1e3a8a;
          border: none;
          border-radius: 6px;
          cursor: pointer;
        }}
        .actions button:hover {{
          background: #1d4ed8;
        }}
        .diagram-box {{
          border: 1px solid #e2e8f0;
          border-radius: 8px;
          padding: 16px;
          overflow: auto;
          background: #ffffff;
          min-height: 380px;
          display: flex;
          justify-content: center;
          align-items: flex-start;
        }}
        .diagram-box svg {{
          max-width: 100%;
          height: auto;
        }}
        .error-box {{
          color: #b91c1c;
          background: #fef2f2;
          border: 1px solid #fecaca;
          padding: 12px;
          border-radius: 6px;
          font-size: 13px;
          white-space: pre-wrap;
        }}
      </style>
      <script src="https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"></script>
    </head>
    <body>
      <div class="toolbar">
        <span class="title">{html.escape(title)}</span>
        <div class="actions">
          <button onclick="downloadSVG()">Exporter SVG</button>
          <button onclick="downloadPNG()">Exporter PNG</button>
        </div>
      </div>
      <div id="container-{safe_filename}" class="diagram-box">
        <span>Chargement du diagramme...</span>
      </div>
      <script>
        const diagramCode = {code_json};
        const container = document.getElementById("container-{safe_filename}");

        async function drawDiagram() {{
          if (typeof mermaid === "undefined") {{
            container.innerHTML = '<div class="error-box">Impossible de charger Mermaid.js (vérifiez la connexion internet ou exportez le fichier .mmd).</div>';
            return;
          }}
          try {{
            mermaid.initialize({{
              startOnLoad: false,
              theme: "default",
              securityLevel: "loose",
              flowchart: {{ useMaxWidth: true, htmlLabels: true }}
            }});
            const {{ svg }} = await mermaid.render("svg-{safe_filename}-" + Date.now(), diagramCode);
            container.innerHTML = svg;
          }} catch (err) {{
            container.innerHTML = '<div class="error-box">Erreur de rendu Mermaid : ' + err.message + '</div>';
          }}
        }}

        window.addEventListener("DOMContentLoaded", drawDiagram);

        function getSvgElement() {{
          return container ? container.querySelector("svg") : null;
        }}

        function downloadSVG() {{
          const svg = getSvgElement();
          if (!svg) {{
            alert("Le diagramme SVG n'est pas encore prêt.");
            return;
          }}
          const serializer = new XMLSerializer();
          const source = serializer.serializeToString(svg);
          const blob = new Blob([source], {{ type: "image/svg+xml;charset=utf-8" }});
          const url = URL.createObjectURL(blob);
          const a = document.createElement("a");
          a.href = url;
          a.download = "{safe_filename}.svg";
          a.click();
          URL.revokeObjectURL(url);
        }}

        function downloadPNG() {{
          const svg = getSvgElement();
          if (!svg) {{
            alert("Le diagramme SVG n'est pas encore prêt.");
            return;
          }}
          const serializer = new XMLSerializer();
          const svgStr = serializer.serializeToString(svg);
          const img = new Image();
          const svgBlob = new Blob([svgStr], {{ type: "image/svg+xml;charset=utf-8" }});
          const url = URL.createObjectURL(svgBlob);
          img.onload = function () {{
            const rect = svg.getBoundingClientRect();
            const scale = 2;
            const canvas = document.createElement("canvas");
            canvas.width = Math.max(rect.width, 800) * scale;
            canvas.height = Math.max(rect.height, 400) * scale;
            const ctx = canvas.getContext("2d");
            ctx.fillStyle = "#ffffff";
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            ctx.scale(scale, scale);
            ctx.drawImage(img, 0, 0);
            URL.revokeObjectURL(url);
            canvas.toBlob(function (pngBlob) {{
              const pngUrl = URL.createObjectURL(pngBlob);
              const a = document.createElement("a");
              a.href = pngUrl;
              a.download = "{safe_filename}.png";
              a.click();
              URL.revokeObjectURL(pngUrl);
            }}, "image/png");
          }};
          img.src = url;
        }}
      </script>
    </body>
    </html>
    """
    components.html(html_content, height=height, scrolling=True)
