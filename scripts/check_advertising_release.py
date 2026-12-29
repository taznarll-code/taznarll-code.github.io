"""Offline release assessment only: never deploys, requests review or enables ads."""
import argparse
import copy
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
REVIEW = (
    "hosting_comercial", "backup_restaurado", "autorizacion_publicacion",
    "publicacion_http", "calidad_editorial", "navegacion_movil_escritorio",
    "search_console", "responsable_y_canal_privado",
    "inventario_y_aviso_privacidad", "red_y_almacenamiento_sin_anuncios",
    "autorizacion_reenvio_adsense",
)
ADS = REVIEW + (
    "aprobacion_adsense", "cmp_certificada_tcf", "pruebas_consentimiento_revocacion",
    "ubicaciones_publicitarias", "autorizacion_activacion",
)

def blockers(record, phase):
    if (type(record.get("schema")) is not int or record["schema"] != 1
            or record.get("scope") != "portal_publico"
            or record.get("ads_enabled") is not False):
        raise ValueError("Invalid record or ads_enabled is not explicitly false")
    controls = record.get("controls")
    if not isinstance(controls, dict) or set(controls) != set(ADS):
        raise ValueError("Missing or unexpected release controls")
    for key, entry in controls.items():
        if not isinstance(entry, dict) or set(entry) != {"state", "evidence"}:
            raise ValueError("Malformed control: " + key)
        if entry["state"] not in ("pending", "verified", "failed") or not isinstance(entry["evidence"], str):
            raise ValueError("Invalid state or evidence: " + key)
        if entry["state"] == "verified" and not entry["evidence"].strip():
            raise ValueError("Verification without evidence: " + key)
    return [key for key in (REVIEW if phase == "review" else ADS)
            if controls[key]["state"] != "verified"]

def self_test(record):
    assert len(blockers(record, "review")) == 11
    assert len(blockers(record, "ads")) == 16
    fixture = copy.deepcopy(record)
    for k in REVIEW:
        fixture["controls"][k] = {"state": "verified", "evidence": "synthetic fixture only"}
    assert not blockers(fixture, "review")
    assert len(blockers(fixture, "ads")) == 5
    for k in ADS:
        fixture["controls"][k] = {"state": "verified", "evidence": "synthetic fixture only"}
    assert not blockers(fixture, "ads")
    fixture["controls"]["cmp_certificada_tcf"]["state"] = "failed"
    assert blockers(fixture, "ads") == ["cmp_certificada_tcf"]
    for mutation in ("missing", "no_evidence", "ads_enabled", "schema_bool", "unknown_state"):
        obj = copy.deepcopy(fixture)
        if mutation == "missing":
            del obj["controls"]["cmp_certificada_tcf"]
        elif mutation == "no_evidence":
            obj["controls"]["cmp_certificada_tcf"] = {"state": "verified", "evidence": " "}
        elif mutation == "ads_enabled":
            obj["ads_enabled"] = True
        elif mutation == "schema_bool":
            obj["schema"] = True
        else:
            obj["controls"]["cmp_certificada_tcf"]["state"] = "approved"
        try:
            blockers(obj, "ads")
        except ValueError:
            continue
        raise AssertionError("Unsafe fixture accepted: " + mutation)
    print("OK: 11 release-gate assertions; synthetic fixtures only")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=("status", "review", "ads"), default="status")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    record = json.loads((ROOT / "docs/portal-release-gate.json").read_text())
    try:
        review = blockers(record, "review")
        ads = blockers(record, "ads")
    except ValueError as exc:
        print("BLOCKED: " + str(exc), file=sys.stderr)
        return 2
    if args.self_test:
        # Keep tests anchored to the initial deliberately unapproved fixture.
        initial = copy.deepcopy(record)
        for key in ADS:
            initial["controls"][key] = {"state": "pending", "evidence": ""}
        self_test(initial)
    # A passing static no-ad review is distinct from real runtime evidence.
    subprocess.run([sys.executable, str(ROOT / "scripts/check_privacy.py")], check=True)
    for name, pending in (("review", review), ("ads", ads)):
        print(f"{name}: {len(pending)} blockers")
        for key in pending:
            print(" - " + key)
    if args.phase == "status":
        return 0
    pending = review if args.phase == "review" else ads
    if pending:
        return 2
    print("Evidence register complete: manual independent approval still required; no action performed.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
