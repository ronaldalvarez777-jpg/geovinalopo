"""Contraste de barreras y relaciones OSM; no altera el grafo ni calcula rutas."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from grafo_diagnostico import load_graph, access

SUPPORTED = {"no_left_turn", "no_right_turn", "no_straight_on", "no_u_turn",
             "only_left_turn", "only_right_turn", "only_straight_on", "only_u_turn"}

def classify_turn(g, relation):
    tags = relation.get("tags", {})
    if tags.get("type") != "restriction" or set(tags) != {"type", "restriction"}:
        return "perfil_o_etiquetas_pendientes"
    rule = tags["restriction"]
    if rule not in SUPPORTED:
        return "tipo_no_modelizado"
    members = relation.get("members", [])
    if len(members) != 3 or {(m.get("role"), m.get("type")) for m in members} != {
            ("from", "way"), ("via", "node"), ("to", "way")}:
        return "estructura_no_modelizada"
    refs = {m["role"]: m["ref"] for m in members}
    via = refs["via"]
    if via not in g:
        return "via_ausente"
    incoming = [(u, v, k, a) for u, v, k, a in g.in_edges(via, keys=True, data=True)
                if a["way_id"] == refs["from"]]
    outgoing = [(u, v, k, a) for u, v, k, a in g.out_edges(via, keys=True, data=True)
                if a["way_id"] == refs["to"]]
    if not incoming:
        return "sin_arco_entrante"
    if not outgoing:
        return "sin_arco_saliente"
    pairs = [(i, o) for i in incoming for o in outgoing]
    if rule.endswith("u_turn") and refs["from"] == refs["to"]:
        pairs = [(i, o) for i, o in pairs if i[0] == o[1] and
                 i[3]["segment_index"] == o[3]["segment_index"]]
    if len(pairs) != 1:
        return "transicion_ambigua"
    return "candidata_no_aplicada" if rule.startswith("no_") else "candidata_only_aplicacion_pendiente"

def audit(g, raw):
    d = json.loads(raw)
    if not isinstance(d, dict) or d.get("remark") or not isinstance(d.get("elements"), list) or not d["elements"]:
        raise ValueError("Respuesta de restricciones incompleta")
    stamp = d.get("osm3s", {}).get("timestamp_osm_base")
    if not stamp:
        raise ValueError("Falta fecha OSM")
    seen=set()
    counts, barriers, accesses, turns, statuses, match = (Counter() for _ in range(6))
    for e in d["elements"]:
        key = (e["type"], e["id"])
        if key in seen:
            raise ValueError("Elemento duplicado")
        seen.add(key)
        t = e.get("tags", {})
        counts[e["type"]] += 1
        if e["type"] == "node":
            if e["id"] not in g:
                match["ausente"] += 1
            elif (e.get("lon"), e.get("lat")) != (g.nodes[e["id"]]["lon"], g.nodes[e["id"]]["lat"]):
                match["coordenadas_distintas"] += 1
            else:
                match["id_y_coordenadas_coinciden"] += 1
            if "barrier" in t:
                barriers[t["barrier"]] += 1
            if "ford" in t:
                counts["nodos_ford"] += 1
            accesses[access(t)] += 1
        elif e["type"] == "relation":
            turns[t.get("restriction", "otra")] += 1
            statuses[classify_turn(g,e)] += 1
        else:
            raise ValueError("Tipo de elemento inesperado")
    return {"estado":"contraste_diagnostico_sin_aplicar_restricciones",
            "fuente":"OpenStreetMap; colaboradores OSM, ODbL 1.0; Overpass",
            "timestamp_grafo":g.graph.get("source_timestamp"),"timestamp_complemento":stamp,
            "sha256_complemento":hashlib.sha256(raw).hexdigest(),
            "bytes_complemento":len(raw),"elementos":len(seen),"conteos":dict(counts),
            "nodos_barreras_por_tipo":dict(barriers),"cotejo_nodos":dict(match),
            "etiquetas_acceso_nodos":dict(accesses),"relaciones_por_tipo":dict(turns),
            "diagnostico_relaciones":dict(statuses),
            "advertencias":["Candidata significa correspondencia topológica, no validación de circulación.",
                            "No se aplican reglas de giro, ni se fusionan reglas only, ni se excluyen barreras.",
                            "Instantáneas distintas; coincidencia de IDs/coords no certifica versiones iguales de ways.",
                            "Vados y barreras OSM no equivalen a cierres, calados o estructuras verificadas."]}

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("red",type=Path);p.add_argument("complemento",type=Path);p.add_argument("salida",type=Path)
    a=p.parse_args()
    g,_=load_graph(a.red.read_bytes())
    summary=audit(g,a.complemento.read_bytes())
    with a.salida.open("x", encoding="utf-8") as f:
        json.dump(summary,f,ensure_ascii=False,indent=2);f.write("\n")
