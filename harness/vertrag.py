"""Kleiner JSON-Schema-Prüfer ohne Fremdpakete (Teilmenge: type, required,
properties, additionalProperties, enum, items, minimum, maximum, minItems,
maxItems, maxLength). Reicht für die Verträge in vertraege/.

Aufruf: python harness/vertrag.py <schema.json> <daten.json>
Exit 0 = gültig, 1 = ungültig (Fehler auf stderr).
"""
import json
import sys

_TYPEN = {
    "object": dict,
    "array": list,
    "string": str,
    "boolean": bool,
    "integer": int,
    "number": (int, float),
    "null": type(None),
}


def _passt_typ(wert, typ):
    if isinstance(typ, list):
        return any(_passt_typ(wert, t) for t in typ)
    if typ in ("integer", "number") and isinstance(wert, bool):
        return False
    return isinstance(wert, _TYPEN[typ])


def pruefe(schema, daten, pfad="$"):
    """Gibt eine Liste von Fehlermeldungen zurück (leer = gültig)."""
    fehler = []
    typ = schema.get("type")
    if typ and not _passt_typ(daten, typ):
        return [f"{pfad}: erwartet {typ}, ist {type(daten).__name__}"]
    if "enum" in schema and daten not in schema["enum"]:
        fehler.append(f"{pfad}: {daten!r} nicht in {schema['enum']}")
    if isinstance(daten, dict):
        for feld in schema.get("required", []):
            if feld not in daten:
                fehler.append(f"{pfad}: Pflichtfeld '{feld}' fehlt")
        props = schema.get("properties", {})
        for feld, wert in daten.items():
            if feld in props:
                fehler += pruefe(props[feld], wert, f"{pfad}.{feld}")
            elif schema.get("additionalProperties") is False:
                fehler.append(f"{pfad}: unerwartetes Feld '{feld}'")
    if isinstance(daten, list):
        if "minItems" in schema and len(daten) < schema["minItems"]:
            fehler.append(f"{pfad}: weniger als {schema['minItems']} Einträge")
        if "maxItems" in schema and len(daten) > schema["maxItems"]:
            fehler.append(f"{pfad}: mehr als {schema['maxItems']} Einträge")
        if "items" in schema:
            for i, eintrag in enumerate(daten):
                fehler += pruefe(schema["items"], eintrag, f"{pfad}[{i}]")
    if isinstance(daten, str) and "maxLength" in schema and len(daten) > schema["maxLength"]:
        fehler.append(f"{pfad}: länger als {schema['maxLength']} Zeichen")
    if isinstance(daten, (int, float)) and not isinstance(daten, bool):
        if "minimum" in schema and daten < schema["minimum"]:
            fehler.append(f"{pfad}: kleiner als {schema['minimum']}")
        if "maximum" in schema and daten > schema["maximum"]:
            fehler.append(f"{pfad}: grösser als {schema['maximum']}")
    return fehler


def main(argv):
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        schema = json.load(f)
    with open(argv[2], encoding="utf-8") as f:
        daten = json.load(f)
    fehler = pruefe(schema, daten)
    for zeile in fehler:
        print(zeile, file=sys.stderr)
    print("gültig" if not fehler else f"ungültig: {len(fehler)} Fehler")
    return 0 if not fehler else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
