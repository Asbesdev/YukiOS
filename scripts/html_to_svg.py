from pathlib import Path
import re
import sys


def wrap_html_in_svg(html_text: str) -> str:
  # Wrap inline <script> bodies in CDATA so XML parsers don't choke on <, >, or &
  def cdata_replacer(match: re.Match) -> str:
    attrs = match.group(1) or ""
    body = match.group(2)
    if "CDATA" in body:
      return f"<script{attrs}>{body}</script>"
    safe_body = body.replace("]]>", "]]]]><![CDATA[>")
    return f"<script{attrs}>\n//<![CDATA[\n{safe_body}\n//]]>\n</script>"

  processed = re.sub(
      r"<script([^>]*)>(.*?)</script>",
      cdata_replacer,
      html_text,
      flags=re.DOTALL | re.IGNORECASE,
  )

  # Close common void HTML elements for strict XML compliance
  for tag in ("meta", "link", "br", "hr", "img", "input"):
    processed = re.sub(
        rf"<{tag}([^>]*?)(?<!/)>",
        rf"<{tag}\1 />",
        processed,
        flags=re.IGNORECASE,
    )

  return f"""<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <foreignObject width="100%" height="100%">
    <html xmlns="http://www.w3.org/1999/xhtml">
      <head>
        <meta charset="utf-8" />
        <style>
          html, body {{
            margin: 0;
            padding: 0;
            width: 100%;
            height: 100%;
            overflow: hidden;
          }}
        </style>
      </head>
      <body>
{processed}
      </body>
    </html>
  </foreignObject>
</svg>
"""


if __name__ == "__main__":
  src = Path(sys.argv[1])
  dst = Path(sys.argv[2])
  dst.parent.mkdir(parents=True, exist_ok=True)
  dst.write_text(wrap_html_in_svg(src.read_text(encoding="utf-8")), encoding="utf-8")
