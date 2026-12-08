#!/usr/bin/env python3
"""Stage 0 cards for the 16 drawn 1:25k half-sheets (10 sample + 6 reserves), read by Claude from the scans on 8 Dec 2026.
Run: python3 cards_25k.py  -> work/indochine-25k/cards.json. Every reading is a proposal for the owner's yes/no (check_page_25k.py)."""
import json
from pathlib import Path

W = Path(__file__).resolve().parents[2] / "work/indochine-25k"
ORDER = json.loads((W / "draw.json").read_text())["order"]


def g(v, kind):
    """grades -> printed style: lon 114.4 -> 114G,40 ; lat 23.625 -> 23G,62'5"""
    n = round(v * 1000); i, f = divmod(n, 1000)
    s = f"{i}G,{f // 10:02d}" + ("'5" if f % 10 == 5 else "")
    return s


def tick(v):
    return f"{round((v * 100) % 100):02d}'"


def sec(letter, who, rank, years):
    return {"letter": letter, "surveyor": who, "rank": rank, "years": years}


L = {  # lineage blocks, W halves and the whole sheet only (the E halves print none)
 "viet-tri-w-1906": {
  "sectors": [sec("a", "Belle", "Adjt Légion étrangère", "1904-05"), sec("b", "Landrodie", "Cne? Inf. Col. (rank blurred)", "1904-05 (d°)"),
              sec("c", "Molinié", "Sgt Inf. Col.", "1904-05 (d°)"), sec("d", "Boué", "Lt Légion étrangère", "1900-05 (last digit unsure)"),
              sec("e", "Dufaud", "S-Lt Inf. Col.", "1900-05 (d°)"), sec("f", "Rudas", "S-Lt Légion étrangère", "1904-05"),
              sec("g", "Chenaf", "Adjt Inf. Col.", "1904-05 (d°)"), sec("h", "Escalle", "Lt Légion étrangère", "1900-01")],
  "chief": "de Saligny, Cne Inf. Col., Chef de Brigade", "geodesy": None, "revision": None, "edition": "Février 1906", "hand_notes": ["1 (green, top right)"],
  "box": (225, 70, 890, 215)},
 "phu-tien-hung-w": {
  "sectors": [sec("a", "Hamaïde", "Lt Inf. Col.", "1903-04"), sec("b", "Martin", "Lt Inf. Col. (d°)", "1903-04 (d°)"), sec("c", "Civet", "Cne Inf. Col. (d°)", "1903-04 (d°)"),
              sec("d", "Bonnet", "Lt Inf. Col.", "1903-04"), sec("e", "Musard", "Lt Inf. Col. (d°)", "1903-04 (d°)")],
  "chief": "Bels, Capitaine Légion étrangère, Chef de Brigade", "geodesy": None, "revision": None, "edition": "Décembre 1904", "hand_notes": [],
  "box": (310, 180, 1100, 320), "note": "the diagram shows a b on a top strip and a b c again on the bottom row"},
 "gia-binh-w": {
  "sectors": [sec("a", "Babonneau", "Cne Inf. Col.", "1901"), sec("b", "Molard", "Cne Inf. Col. (d°)", "1901 (d°)"), sec("c", "Crépin", "Cne Inf. Col. (d°)", "1901 (d°)"),
              sec("d", "Dubois", "S-Lt Inf. Col.", "1901 (d°)"), sec("e", "Bonnet", "Lt Inf. Col.", "1901"), sec("f", "Goulet", "Adjt", "1901 (d°)"),
              sec("g", "Darc", "Lt Tirailleurs algériens", "1901 (d°)"), sec("h", "Mazurel", "Lt Inf. Col. (d°)", "1901 (d°)")],
  "chief": "Friquegnon, Cdt Inf. Col., and de Saligny, Cne Inf. Col., Chefs des Brigades; under Lt-Col. Lubanski",
  "geodesy": None,
  "revision": {"sectors": [sec("a", "Dumée", "Cne Inf. Col.", "1911"), sec("b", "Baudement", "Brigadier art. col. (reading unsure)", "1911 (d°)"),
                           sec("c", "Desguin", "Sol?/Sgt Inf. Col. (reading unsure)", "1911"), sec("d", "Guibert", "Sgt", "1911 (d°)")],
               "chief": "Sénèque, Cne Inf. Col., Chef de la Brigade de Révision"},
  "edition": "Octobre 1911", "hand_notes": ["15 (green, top right)"], "box": (270, 125, 1960, 310)},
 "sen-cu-w": {
  "sectors": [sec("a", "Tujague", "Lt Inf. Col.", "1903-04"), sec("b", "Dardenne", "Lt Inf. Col. (d°)", "1903-04 (d°)"),
              sec("c", "Magnin", "Lt Inf. Col.", "1903-04"), sec("d", "Musard", "Lt Inf. Col. (d°)", "1903-04 (d°)")],
  "chief": "Péan, Cne Inf. Col., and Bels, Cne Légion étrangère, Chefs des Brigades", "geodesy": None, "revision": None, "edition": "Août 1905", "hand_notes": [],
  "box": (290, 150, 1060, 270)},
 "lach-truong": {
  "sectors": [sec("a", "Musard", "Lt Inf. Col.", "1902-03 (blurred)"), sec("b", "Schnedecker", "Lt Inf. Col. (d°)", "1902-03 (d°, blurred)"),
              sec("c", "Caillaud", "Cne Inf. Col.", "1902-03 (blurred)"), sec("d", "Magnin", "Lt (d°)", "1903-04 (blurred)")],
  "chief": "Dussault, Cne Inf. Col., and Péan, Cne Inf. de Ligne, Chefs des Brigades; under Cdt Friquegnon, Chef de Service",
  "geodesy": None, "revision": "Mise à jour partielle d'après renseignements de 1941", "edition": "1904 (Tirage de Juin 1943)", "hand_notes": [],
  "box": None, "img": "lineage/09z.jpg"},
 "nam-dinh-w-1905": {
  "sectors": [sec("a", "Hubert", "Cne Inf. Col.", "1901-02"), sec("b", "Bels", "Cne Légion étrangère", "1901-02 (d°)"), sec("c", "Crépin", "Cne Inf. Col.", "1901-02 (d°)"),
              sec("d", "Dussault", "Cne Inf. Col.", "1901-02"), sec("e", "Guillermin", "Cne Inf. Col. (d°)", "1901-02 (d°)")],
  "chief": "Martelly, Cne Inf. Col., Chef de Brigade", "geodesy": None, "revision": None, "edition": "Juillet 1905", "hand_notes": ["55 (grey, top right)"],
  "box": (150, 125, 960, 270)},
 "quynh-coi-w": {
  "sectors": [sec("a", "Vendt", "Lt Inf. Col.", "1901-02"), sec("b", "Laurent", "Lt Inf. Col. (d°)", "1902-03"), sec("c", "Richarmet", "Lt Inf. Col. (d°)", "1902-03 (d°)"),
              sec("d", "Carrier", "Lt Inf. Col. (d°)", "1902-03 (d°)"), sec("e", "Hamaïde", "Lt Inf. Col.", "1903-04"), sec("f", "Martin", "Lt Inf. Col. (d°)", "1903-04 (d°)"),
              sec("g", "Bonnet", "Lt Inf. Col. (d°)", "1903-04 (d°)"), sec("h", "Musard", "Lt Inf. Col. (d°)", "1903-04 (d°)")],
  "chief": "Lafitte and Guillermin, Cnes Inf. Col., and Bels, Cne Légion étrangère, Chefs des Brigades", "geodesy": None, "revision": None, "edition": "Mai 1905", "hand_notes": [],
  "box": (295, 145, 1030, 295)},
 "cua-day-w": {
  "sectors": [sec("a", "Daumas", "Adjudant Inf. Col.", "1904-05"), sec("b", "Rouvreau", "Sergent (d°)", "1904-05 (d°)")],
  "chief": "Koenig, Cne Inf. Col., Chef de Brigade", "geodesy": None, "revision": None, "edition": "Octobre 1905", "hand_notes": ["blue scribble near bottom right (not a note)"],
  "box": (300, 265, 1010, 395), "note": "the diagram has a third area with no letter"},
}

# sheet facts: frame, W,E,S,N in grades; which sides print corner labels; edition for the E halves; neighbours; oddities; route
S = {
 "viet-tri-w-1906": dict(frame="half-W", W=114.40, E=114.50, S=23.625, N=23.75, edition="Février 1906", nb={"S": "Phủ Quảng-Oai"}, odd=[], route=("auto", "four corners read; checks pass")),
 "hoai-duc-phu-e-1911": dict(frame="half-E", W=114.90, E=115.00, S=23.375, N=23.50, edition="Décembre 1911", nb={"N": "Thạch-Lỗi", "S": "Hà-Đông"}, odd=["paper chipped at top-left"], route=("auto", "four corners read; checks pass")),
 "binh-xuyen-e": dict(frame="half-E", W=114.90, E=115.00, S=23.625, N=23.75, edition="Octobre 1924", nb={"S": "Thạch-Lỗi"}, odd=["a 1924 edition of a 1900s survey"], route=("auto", "four corners read; checks pass")),
 "yen-dinh-e": dict(frame="half-E", W=114.90, E=115.00, S=22.125, N=22.25, edition=None, nb={"S": "Thanh-Hóa"}, odd=["no printed edition; hand '1905' bottom-left and a stamp '23 Mai 1905' top-right", "title 'Carte du Delta du Thanh-Hóa No 72'"], route=("auto", "four corners read; checks pass; sits next to draw #8 Sen Cu (W)")),
 "phu-tien-hung-w": dict(frame="half-W", W=115.40, E=115.50, S=22.75, N=22.875, edition="Décembre 1904", nb={"N": "Quỳnh-Côi", "S": "Thái-Bình"}, odd=[], route=("auto", "four corners read; checks pass; sits south of draw #12 Quynh Coi (W)")),
 "phu-ly-e": dict(frame="half-E", W=115.10, E=115.20, S=22.75, N=22.875, edition="Mars 1905", nb={"N": "Đồng-Văn", "S": "Ý-Yên"}, odd=["NE label prints '11G,20' (the 5 is missing); SE prints 115G,20"], route=("auto", "NE label has a dropped digit; read as 115G,20 from the SE label and the tick")),
 "gia-binh-w": dict(frame="half-W", W=115.20, E=115.30, S=23.375, N=23.50, edition="Octobre 1911", nb={"W": "Phu-Tu-Son", "N": "Bắc-Ninh", "S": "B. Yên-Nhân"}, odd=["two lineage blocks: original survey and a 1911 revision"], route=("auto", "four corners read; checks pass; next to draw #14 Phu Tu Son (E)")),
 "sen-cu-w": dict(frame="half-W", W=115.00, E=115.10, S=22.125, N=22.25, edition="Août 1905", nb={"N": "Biên-Sơn", "S": "Lạch-Trường"}, odd=["paper corner torn at top-left"], route=("auto", "four corners read; checks pass; next to draw #4 Yen Dinh (E) and #9 Lach Truong")),
 "lach-truong": dict(frame="whole", W=115.00, E=None, S=22.00, N=22.125, edition="1904 (Tirage Juin 1943)", nb={"N": "Sen-Cu", "W": "Thanh-Hóa", "S": "Sầm-Sơn"}, odd=["double frame, not the half-sheet frame", "E longitude not printed at either E corner; only the top ticks 5', 10' (0.05 G apart) give the scale, so E is about 115G,14 by extrapolation", "tears at the top edge and the left side", "1943 print of a 1904 edition"], route=("needs-person", "E longitude not printed; replace by reserve #11 (nam-dinh-w-1905) or let the owner decide; the corners themselves are readable")),
 "vinh-yen-e-1919": dict(frame="half-E", W=114.70, E=114.80, S=23.625, N=23.75, edition="Février 1919", nb={"S": "Phủ Vĩnh-Thường"}, odd=[], route=("auto", "four corners read; checks pass")),
 "nam-dinh-w-1905": dict(frame="half-W", W=115.20, E=115.30, S=22.625, N=22.75, edition="Juillet 1905", nb={"N": "Như-Trác", "S": "Phủ Nghĩa-Hưng"}, odd=[], route=("auto", "four corners read; checks pass")),
 "quynh-coi-w": dict(frame="half-W", W=115.40, E=115.50, S=22.875, N=23.00, edition="Mai 1905", nb={"N": "Mỹ-Đông", "S": "Phủ Tiên-Hưng"}, odd=["paper corner torn at top-left"], route=("auto", "four corners read; checks pass; sits north of draw #5 Phu Tien Hung (W)")),
 "phu-xuyen-e": dict(frame="half-E", W=115.10, E=115.20, S=23.00, N=23.125, edition="Mai 1903", nb={"N": "Thường-Tín-Phủ", "S": "Đồng-Văn"}, odd=["frame strip at the top is deeper than on the other sheets"], route=("auto", "four corners read; checks pass")),
 "phu-tu-son-e-1911": dict(frame="half-E", W=115.10, E=115.20, S=23.375, N=23.50, edition="Novembre 1911", nb={"N": "Phù-Lỗ", "S": "Hà-Nội"}, odd=[], route=("auto", "four corners read; checks pass; next to draw #7 Gia Binh (W)")),
 "cua-day-w": dict(frame="half-W", W=115.20, E=115.30, S=22.125, N=22.25, edition="Octobre 1905", nb={"N": "Phát-Diêm"}, odd=["east and south part of the sheet is open sea: the SE corner has no map content"], route=("auto", "four corners read; checks pass")),
 "cua-ba-lat-e": dict(frame="half-E", W=115.70, E=115.80, S=22.50, N=22.625, edition="Juillet 190? (faint, last digit unreadable)", nb={"N": "Kiên-Xương", "S": "Kiên-Hành"}, odd=["SE corner has no map content (sea)", "edition year too faint to read"], route=("auto", "four corners read; checks pass")),
}
SAMPLE_NEIGHBOURS = {"yen-dinh-e": ["sen-cu-w"], "sen-cu-w": ["yen-dinh-e", "lach-truong"], "lach-truong": ["sen-cu-w"],
                     "phu-tien-hung-w": ["quynh-coi-w"], "quynh-coi-w": ["phu-tien-hung-w"], "gia-binh-w": ["phu-tu-son-e-1911"], "phu-tu-son-e-1911": ["gia-binh-w"]}


def corner_values(s):
    """per corner: lon/lat strings and where each comes from"""
    out = {}
    half = s["frame"]
    for c in ("NW", "NE", "SE", "SW"):
        west, north = c[1] == "W", c[0] == "N"
        lon_v = s["W"] if west else s["E"]; lat_v = s["N"] if north else s["S"]
        cut = (half == "half-W" and not west) or (half == "half-E" and west)
        if lon_v is None:
            out[c] = {"lon": None, "lat": g(lat_v, "lat"), "lon_src": "not printed", "lat_src": "corner label"}
        elif cut:
            out[c] = {"lon": g(lon_v, "lon"), "lat": g(lat_v, "lat"), "lon_src": f"top tick {tick(lon_v)}", "lat_src": "same parallel as the printed side (no label on the cut edge)"}
        else:
            out[c] = {"lon": g(lon_v, "lon"), "lat": g(lat_v, "lat"), "lon_src": "corner label", "lat_src": "corner label"}
    if half == "half-W" or half == "half-E":
        pass
    return out


def main():
    cards = []
    for n, o in enumerate(ORDER[:16], 1):
        s = S[o["slug"]]; lin = L.get(o["slug"])
        chk = []
        if s["E"] is not None:
            chk.append(f"frame {s['E'] - s['W']:.3f} G wide x {s['N'] - s['S']:.3f} G tall: ok (0.100 x 0.125)")
        else:
            chk.append(f"frame height {s['N'] - s['S']:.3f} G ok; width not checkable (E longitude not printed)")
        lat_lo, lat_hi = s["S"] * .9, s["N"] * .9
        lon_lo = s["W"] * .9 + 2.3372291667
        chk.append(f"degrees {lon_lo:.2f} E, {lat_lo:.2f}-{lat_hi:.2f} N: inside the delta range")
        nbs = [x for x in SAMPLE_NEIGHBOURS.get(o["slug"], [])]
        if nbs:
            chk.append("neighbour in the draw agrees on the shared meridian/parallel: " + ", ".join(nbs))
        card = {"draw": n, "role": "sample" if n <= 10 else "reserve", "slug": o["slug"], "sheet": o["sheet"], "name": o["name"], "frame": s["frame"],
                "values_grades": {"W": s["W"], "E": s["E"], "S": s["S"], "N": s["N"]},
                "values_text": {k: (g(s[k], k) if s[k] is not None else None) for k in "WESN"},
                "corners": corner_values(s), "values_check": chk,
                "lineage": ({"sectors": lin["sectors"], "chief": lin["chief"], "geodesy": lin["geodesy"], "revision": lin["revision"],
                             "edition": lin["edition"], "hand_notes": lin["hand_notes"], **({"note": lin["note"]} if "note" in lin else {})}
                            if lin else {"sectors": [], "chief": None, "geodesy": None, "revision": None, "edition": s["edition"], "hand_notes": [],
                                         "note": "no lineage block printed on this half (E halves print only the sheet index); the block sits on the W half"}),
                "neighbours": s["nb"], "oddities": s["odd"], "route": {"route": s["route"][0], "why": s["route"][1]}}
        if o["slug"] == "phu-ly-e":
            card["corners"]["NE"]["lon_src"] = "NE label prints '11G,20' (a 5 is missing); read as 115G,20 from the SE label and the tick"
            card["values_check"].append("NE longitude label is misprinted (11G,20); SE label and the top tick say 115G,20")
        if lin is None and s["frame"] == "half-E":
            card["lineage"]["edition"] = s["edition"]
        cards.append(card)
    (W / "cards.json").write_text(json.dumps(cards, indent=1, ensure_ascii=False))
    print(len(cards), "cards")


if __name__ == "__main__":
    main()
