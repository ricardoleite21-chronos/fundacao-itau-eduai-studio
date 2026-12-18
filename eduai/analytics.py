"""Exportação segura de indicadores sem fórmulas de planilha."""
import csv
import io

FIELDS = ("id","date","status","topic","level","engine","minutes","adaptations")

def csv_bytes(rows):
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer,fieldnames=FIELDS)
    writer.writeheader()
    for row in rows:
        sanitized = {}
        for key in FIELDS:
            value = row[key]
            if isinstance(value,str) and value.lstrip().startswith(("=","+","-","@","\t","\r")):
                value = "'" + value
            sanitized[key] = value
        writer.writerow(sanitized)
    return buffer.getvalue().encode("utf-8-sig")
