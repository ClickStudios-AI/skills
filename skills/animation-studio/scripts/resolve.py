"""Resolve a cast against a Click Studios catalog snapshot. Offline. No network calls."""
import argparse, json, re, sys
from urllib.parse import urlparse
from pathlib import Path

ALIAS = re.compile(r'[a-z][a-z0-9_]*')
def check(ok, why):
    if not ok:
        raise ValueError(why)

def resolve(project, names, mode, catalog, model, duration, ratio):
    check(mode in ("image", "frame", "multi"), "Unknown mode")
    refs = {}
    for item in project["cards"]:
        if item["tab"] != "refs":
            continue
        key = item["name"].removeprefix("@")
        check(ALIAS.fullmatch(key), "Invalid alias: "+key)
        check(key not in refs, "Duplicate alias: "+key)
        refs[key] = item
    keys = [s.removeprefix("@") for s in names]
    check(keys and len(keys)==len(set(keys)), "Missing or repeated reference")
    urls, families = [], set()
    for key in keys:
        check(key in refs, "Missing @"+key)
        item = refs[key]
        check(item["status"]=="approved", "Pending approval: @"+key)
        family = item.get("family") or key
        check(family not in families, "Two versions of "+family)
        families.add(family)
        url = item.get("url","")
        addr = urlparse(url)
        check(addr.scheme=="https" and addr.hostname and not addr.username and not addr.password and not any(c.isspace() for c in url), "Missing usable HTTPS URL: @"+key)
        urls.append(url)
    check(len(set(urls))==len(urls), "Same file mapped twice")
    entry = next((m for m in catalog["models"] if m["id"]==model),None)
    check(entry is not None, "Model not in supplied catalog")
    schema = entry["options"]
    if mode=="frame":
        check(len(keys)==1 and refs[keys[0]].get("kind")=="frame", "Supply exactly one approved scene frame, never a sheet")
        check(refs[keys[0]].get("ratio")==ratio, "Frame shape must match the intended output")
        field=next((k for k in ("image_url","start_image_url") if k in schema),None)
        check(field, "Missing first-frame field")
        opts={field:urls[0]}
    else:
        fields=[k for k in ("image_urls","reference_image_urls") if schema.get(k,{}).get("type")=="array"]
        check(len(fields)==1,"Need one documented list: image_urls or reference_image_urls. Stop.")
        field=fields[0]
        spec=schema[field]
        check(spec.get("items",{}).get("type","string")=="string","Structured references need a specific adapter")
        check(spec.get("minItems",1)<=len(urls)<=spec.get("maxItems",1),"Reference count outside documented range")
        opts={field:urls}
    if mode=="image":
        check(entry["category"]=="image" and model=="gpt-image-2","Use GPT Image 2 for studio images")
        opts.update(image_size="landscape_16_9")
    else:
        check(entry["category"]=="video" and (model=="happywan" or model.startswith("alibaba-happy-wan-")),"Studio video requires HappyWan")
        check(2<=duration<=30,"Split at a complete beat")
        opts.update(duration=duration,resolution="480p")
        if mode=="multi":
            opts.update(aspect_ratio=ratio)
        for audio_field in ("audio","generate_audio"):
            if audio_field in schema:
                opts[audio_field]=True
                break
    for field,value in opts.items():
        check(field in schema,"Unknown option "+field)
        spec=schema[field]
        if "enum" in spec:
            check(value in spec["enum"],"Unsupported "+field)
        if field=="duration":
            check(spec.get("minimum",2)<=value<=spec.get("maximum",30),"Duration exceeds current model limits")
    check(set(entry.get("required",[]))-{"prompt"}<=set(opts),"Other inputs required")
    return dict(status="draft_only",model=model,bindings=keys,options=opts)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project",type=Path)
    parser.add_argument("catalog",type=Path)
    parser.add_argument("mode",choices=["image","frame","multi"])
    parser.add_argument("names",nargs="+")
    parser.add_argument("--model")
    parser.add_argument("--duration",type=int,default=8)
    parser.add_argument("--ratio",default="9:16")
    args=parser.parse_args()
    try:
        files=[json.loads(p.read_text(encoding="utf-8-sig")) for p in (args.project,args.catalog)]
        model=args.model or {"image":"gpt-image-2","frame":"happywan","multi":"alibaba-happy-wan-prime-ref2v"}[args.mode]
        print(json.dumps(resolve(files[0],args.names,args.mode,files[1],model,args.duration,args.ratio),indent=2))
    except (KeyError,TypeError,ValueError,AttributeError,OSError) as e:
        sys.exit("Stopped: "+str(e))
