"""Public GitHub issue alerts for verified PPGDH edital changes or monitor failures.
Reads only monitor-status.json. Never includes applicant personal data.
Dedupes by open issue title; GH_TOKEN and issues:write are required.
"""
import json
import os
import subprocess
from pathlib import Path

STATUS_PATH = Path(os.environ.get("HORIZONTE_MONITOR_STATUS", "monitor-status.json"))
DRY = os.environ.get("MONITOR_ALERT_DRY_RUN") == "1"
REPO = os.environ.get("GITHUB_REPOSITORY", "mesquita1991/ppgdh-2027-estudos")

def cli(args):
    result = subprocess.run(["gh", *args, "--repo", REPO], capture_output=True, text=True, timeout=25, check=False)
    if result.returncode:
        raise RuntimeError("GitHub issue operation failed: " + result.stderr[:180])
    return result.stdout

def main():
    data = json.loads(STATUS_PATH.read_text(encoding="utf-8"))
    alerts = data.get("alerts", [])
    if not isinstance(alerts, list):
        alerts = []
    relevant = []
    if data.get("status") != "verificado":
        bad = [x.get("id", "?") for x in data.get("sources", []) if x.get("status") != "verificado"]
        bad += [x.get("type", "?") for x in data.get("attachments", []) if x.get("status") != "verificado"]
        relevant.append(("PPGDH 2027: falha de monitoramento oficial",
            "O monitoramento não confirmou cobertura integral.\n\n"
            "Última tentativa: " + str(data.get("checked_at", "não registrada")) + "\n"
            "Fontes com problema: " + ", ".join(bad[:15]) + "\n"
            "Verifique o estado publicado em monitor-status.json e o edital no SIGAA."))
    for alert in alerts[:30]:
        if not isinstance(alert, dict):
            continue
        key = str(alert.get("source") or alert.get("id") or "fonte")[:70]
        if not key.replace("_", "").replace("-", "").isalnum():
            continue
        label = str(alert.get("type", "fonte_alterada"))[:90]
        relevant.append(("PPGDH 2027: alteração oficial detectada — " + key,
            "Alteração detectada pelo monitor automático.\n\n"
            "Fonte: " + key + "\nTipo: " + label + "\n"
            "Data da tentativa: " + str(data.get("checked_at", "")) + "\n"
            "Verifique o SIGAA e o PDF antes de qualquer decisão."))
    if not relevant:
        print("Sem alterações nem falhas: nenhuma notificação criada.")
        return
    if DRY:
        print(json.dumps({"dry_run": True, "would_create": [x[0] for x in relevant]}, ensure_ascii=False))
        return
    if not os.environ.get("GH_TOKEN"):
        raise RuntimeError("GH_TOKEN ausente: alertas não podem ser emitidos.")
    open_issues = json.loads(cli(["issue", "list", "--state", "open", "--limit", "100", "--json", "title"]))
    titles = {x["title"] for x in open_issues}
    created = 0
    for title, body in relevant:
        if title in titles:
            print("Alerta já aberto: " + title)
            continue
        cli(["issue", "create", "--title", title,
             "--body", body + "\n\nEdital: https://sigaa.ufpb.br/publico/processo-seletivo/editais/49486797"])
        titles.add(title)
        created += 1
    print("Novos alertas públicos criados:", created)

if __name__ == "__main__":
    main()
