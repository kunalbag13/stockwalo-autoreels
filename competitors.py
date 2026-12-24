"""Read-only: public top posts of other finance creators via IG business_discovery (posts nothing).
Prints, per account, the best recent posts by likes+comments with their captions, so we can learn hooks, CTAs and hashtags."""
import os
import re
import sys

import requests

GRAPH = "https://graph.facebook.com/v21.0"
TOKEN = os.environ["IG_TOKEN"]
ME = "17841465033661320"
HANDLES = sys.argv[1:] or ['freehouseplanindia', 'indianfloorplans', 'house__plan', 'makemyhouse', 'makemyhouse.official', 'nakshewala', 'housegyan', 'houseyog', 'archi_floor_plans', 'amhouseplan', 'civil.pathshala', 'civilpathshala', 'floorplanhomes', 'terriblefloorplans', 'dk3dhomedesign', 'hsdesign', 'archbytes', 'creativearchitects', 'gopalarchitecture', 'nirala.construction', 'niralaconstruction', 'constructionzone', 'officialconstructionzone', '91homes', 'housedesignsindia', 'smallhouseplan', 'small_house_plan', 'houseplandesign', 'house_plan_design', 'houseplan_', 'houseplans.india', 'homeplan.in', 'ghar_ka_naksha', 'gharkanaksha', 'gharka.naksha', 'nakshabanwao', 'nakshaghar', '3dhouseplan', '3d_house_plan', 'floorplan.india', 'the.floorplan', 'floor_plan_design', 'pkfloorplan_24', 'pk_interior24', 'designszavia', 'civilengineerdeepakkumar', 'civil_engineer_deepak', 'engineersubhash', 'technocratanshul', 'builditHome', 'buildithome', 'buildofy', 'vastu_house_plan', 'vastuhouseplan', 'civilusers', 'civil_engineering_plans', 'lifeisawesomecivil', 'studio_matrx', 'architect.india', 'architectsofindia', 'cad_house_plan', 'houseplansdaily', 'houseplanfiles', 'indianhouseplanz', 'thehousedesignhub', 'housedesignhub', 'brickandbolt', 'bricknbolt', 'wehouse_in', 'uclean', 'interiorcompany', 'livspace', 'homelane', 'decorpot', 'simplifyyourspace', 'interiorcoach', 'planmyhome.in']
F = "business_discovery.username({u}){{username,followers_count,media_count,media.limit(50){{caption,like_count,comments_count,view_count,media_type,media_product_type,timestamp,permalink}}}}"

for u in HANDLES:
    r = requests.get(f"{GRAPH}/{ME}", params={"fields": F.format(u=u), "access_token": TOKEN}, timeout=40).json()
    bd = r.get("business_discovery")
    if not bd:
        print(f"\n### {u}: not available ({(r.get('error') or {}).get('message', '')[:90]})")
        continue
    posts = (bd.get("media") or {}).get("data", [])
    for p in posts:
        p["eng"] = (p.get("view_count") or 0) or 20*((p.get("like_count") or 0) + 3 * (p.get("comments_count") or 0))
    posts.sort(key=lambda p: -p["eng"])
    avg = sum(p["eng"] for p in posts) / max(1, len(posts))
    kinds = {}
    for p in posts:
        k = p.get("media_product_type", "") + "/" + p.get("media_type", "")
        kinds.setdefault(k, []).append(p["eng"])
    print(f"\n### @{bd['username']}  followers {bd.get('followers_count')}  posts {bd.get('media_count')}  last{len(posts)} avg eng {avg:.0f}")
    print("   by type:", {k: f"{len(v)} posts, avg {sum(v) / len(v):.0f}" for k, v in kinds.items()})
    for p in posts[:5]:
        cap = (p.get("caption") or "").replace("\n", " ⏎ ")
        tags = re.findall(r"#\w+", cap)
        print(f" - {p['timestamp'][:10]} {p.get('media_product_type')}/{p.get('media_type')} VIEWS {p.get('view_count')} likes {p.get('like_count')} comments {p.get('comments_count')} "
              f"tags {len(tags)} len {len(cap)} {p.get('permalink')}")
        print("   CAP:", cap[:170])
