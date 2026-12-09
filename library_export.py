"""Export library entries without changing the database."""
import csv
import io
import json

def export_json(posts):
    return json.dumps(posts, ensure_ascii=False, indent=2)

def export_csv(posts):
    fields = ["id","topic","tone","industry","category","kind","favorite","created_at","updated_at","content","source_content","preferences"]
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    for post in posts:
        # Prevent spreadsheet formula execution when opening untrusted text.
        writer.writerow({k: ("'" + v if isinstance(v,str) and v.lstrip().startswith(("=","+","-","@","\t","\r","\n")) else v) for k,v in post.items()})
    return output.getvalue()

def export_txt(posts):
    return "\n\n".join(f"{p.get('topic','')}\n{p.get('content','')}" for p in posts)
