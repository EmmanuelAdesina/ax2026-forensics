import json

d = json.load(open("docs/data-api-openapi.json", encoding="utf-8"))
for name in ["Trade", "Activity"]:
    print("====", name)
    print(json.dumps(d["components"]["schemas"][name], indent=1)[:4000])
