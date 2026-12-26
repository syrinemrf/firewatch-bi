import json, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import shape, Point, MultiPoint, box
from shapely.ops import voronoi_diagram, unary_union
from shapely import affinity
from sqlalchemy import create_engine
E = create_engine("postgresql+psycopg2://neon_user:x@127.0.0.1:5432/neon_test")
g = json.load(open("/home/claude/firewatch-bi/data/raw/geographie/geoboundaries_TUN_ADM0.geojson"))
pays = unary_union([shape(f["geometry"]) for f in g["features"]]).simplify(0.005)
R = box(8, 36, 11, 37.5)
z = pd.read_sql("select zone_code, latitude_meteo::float8 lat, longitude_meteo::float8 lon from dwh.d_zone order by 1", E)
k = 0.80
pts = MultiPoint([(r.lon, r.lat / k) for r in z.itertuples()])
cells = voronoi_diagram(pts, envelope=affinity.scale(box(7, 35, 12, 38.5), yfact=1/k, origin=(0, 0)))
det = pd.read_sql("select latitude::float8 lat, longitude::float8 lon, annee from dwh.v_detection_retenue", E)
noms = {"N1": "Jendouba sud", "N2": "Béja", "N3": "Nabeul ouest", "N4": "Jendouba nord", "N5": "Bizerte", "N6": "Cap Bon"}
fig, ax = plt.subplots(figsize=(7.2, 4.0))
zone_pays = pays.intersection(R)
for c in cells.geoms:
    c2 = affinity.scale(c, yfact=k, origin=(0, 0)).intersection(R).intersection(pays)
    for p in (c2.geoms if hasattr(c2, "geoms") else [c2]):
        if p.geom_type == "Polygon":
            x, y = p.exterior.xy; ax.fill(x, y, color="#F5F4F1", ec="#8A9199", lw=.8)
cols = {2024: "#C9CDD2", 2025: "#8A9199", 2026: "#B4441B"}
for a in [2024, 2025, 2026]:
    d = det[det.annee == a]; ax.scatter(d.lon, d.lat, s=4, color=cols[a], label=f"{a} ({len(d)})", alpha=.8, lw=0)
for r in z.itertuples():
    ax.plot(r.lon, r.lat, marker="^", color="#1D2125", ms=7)
    ax.annotate(f"{r.zone_code} · {noms[r.zone_code]}", (r.lon, r.lat), xytext=(5, 5), textcoords="offset points", fontsize=8, weight="bold", color="#1D2125")
for p in (pays.geoms if hasattr(pays, "geoms") else [pays]):
    x, y = p.exterior.xy; ax.plot(x, y, color="#1D2125", lw=.7)
ax.set_xlim(7.95, 11.15); ax.set_ylim(35.95, 37.6); ax.set_aspect(1 / 0.8)
ax.set_xlabel("longitude (°E)"); ax.set_ylabel("latitude (°N)")
ax.legend(title="détections retenues", fontsize=7, title_fontsize=7, loc="lower right", frameon=True, markerscale=3)
for s in ["top", "right"]: ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig("img/graphes/carte_zones.pdf"); print("ok")
