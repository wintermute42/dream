"""The flow files of the guided acceptance (#315) and what a step means for Dream's settings – pure, no network.

A flow (`acceptance/flows/<story>.json`, schema `acceptance/flow.schema.json`) is one story's script: its steps, each
with what the owner does and should see, the settings it applies (`set`, kept for the story's later steps), variants
to switch between (`compare`, this step only) and the element that is new (`new`, framed in a screenshot).

What the runner does with the settings is decided here:
- `target`: the values a step wants – for every key the story's flow names anywhere, the value of the latest step up
  to this one that sets it (and of the chosen variant), else the value Dream had when the acceptance began. So going
  back to an earlier step takes a later step's settings back as well.
- `restore`: what brings Dream back to how it was – every setting that differs from the start, except the owner's
  setup (`KEEP`: devices, calibration, profiles, what costs money, the drifting worlds), unless the runner set it."""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
FLOWS = os.path.join(HERE, "flows")
SCHEMA_FILE = os.path.join(HERE, "flow.schema.json")

# Settings an acceptance leaves as they are at its end (unless a flow set them): what the owner sets up while following
# a step (device addresses and selections, the camera calibration, the cameras, a performer's or dancer's profile,
# a movement set, the marker colours a glowing phone may change), what costs money (the cloud, Claude's budget) and
# what drifts by itself (the style worlds of Dreamy Eyes and the dream windows). A new setting of that kind belongs here
# (tests/test_acceptance.py looks for setup by its name: *_host, *_sel, *_device, *_profile, calib).
KEEP = frozenset({
    "calib", "cam_device", "flow_device", "wled_host", "hue_bridge", "hue_lamps_sel", "stars_sel",
    "flow_profile", "dance_profile", "dance_set", "marker_l", "marker_r",
    "backend", "cloud_bridge", "claude", "claude_month", "claude_day",
    "world", "world_to", "world_mix",
})


def schema() -> dict:
    with open(SCHEMA_FILE, encoding="utf-8") as f:
        return json.load(f)


# ---------- the part of JSON Schema the flow schema uses ----------
_TYPES = {"object": dict, "array": list, "string": str, "boolean": bool}


def _is(value, kind: str) -> bool:
    if kind == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if kind == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    return isinstance(value, _TYPES[kind])


def schema_errors(value, node: dict, root: dict, where: str = "") -> list[str]:
    """Where value breaks the schema node (the keywords flow.schema.json uses; an unknown keyword is an error of the
    schema itself, so the schema cannot grow a rule that is silently not checked)."""
    if "$ref" in node:
        ref = node["$ref"]
        if not ref.startswith("#/$defs/"):
            raise ValueError(f"unsupported $ref {ref}")
        node = {**root["$defs"][ref[len("#/$defs/"):]], **{k: v for k, v in node.items() if k != "$ref"}}
    at = where or "the flow"
    errors: list[str] = []
    known = {"$schema", "$id", "$defs", "title", "description", "type", "required", "properties", "additionalProperties",
             "items", "minItems", "maxItems", "minLength", "maxLength", "minimum", "enum", "pattern", "minProperties",
             "maxProperties", "propertyNames"}
    if set(node) - known:
        raise ValueError(f"unsupported schema keywords {sorted(set(node) - known)}")
    kinds = node.get("type")
    if kinds is not None:
        kinds = [kinds] if isinstance(kinds, str) else kinds
        if not any(_is(value, k) for k in kinds):
            return [f"{at}: must be {' or '.join(kinds)}"]
    if "enum" in node and value not in node["enum"]:
        errors.append(f"{at}: must be one of {node['enum']}")
    if isinstance(value, str):
        if len(value) < node.get("minLength", 0):
            errors.append(f"{at}: must not be empty" if node["minLength"] == 1 else f"{at}: too short")
        if len(value) > node.get("maxLength", len(value)):
            errors.append(f"{at}: longer than {node['maxLength']} characters")
        if "pattern" in node and not re.search(node["pattern"], value):
            errors.append(f"{at}: does not match {node['pattern']}")
    if _is(value, "number") and "minimum" in node and value < node["minimum"]:
        errors.append(f"{at}: must be at least {node['minimum']}")
    if isinstance(value, list):
        if len(value) < node.get("minItems", 0):
            errors.append(f"{at}: needs at least {node['minItems']} entries")
        if len(value) > node.get("maxItems", len(value)):
            errors.append(f"{at}: at most {node['maxItems']} entries")
        if "items" in node:
            for i, item in enumerate(value):
                errors += schema_errors(item, node["items"], root, f"{at}[{i + 1}]")
    if isinstance(value, dict):
        if len(value) < node.get("minProperties", 0):
            errors.append(f"{at}: must not be empty")
        if len(value) > node.get("maxProperties", len(value)):
            errors.append(f"{at}: at most {node['maxProperties']} entries")
        errors += [f"{at}: '{k}' is missing" for k in node.get("required", ()) if k not in value]
        props = node.get("properties", {})
        extra = node.get("additionalProperties", True)
        for k, v in value.items():
            if "propertyNames" in node:
                errors += schema_errors(k, node["propertyNames"], root, f"{at}: key '{k}'")
            if k in props:
                errors += schema_errors(v, props[k], root, f"{at}.{k}" if where else k)
            elif extra is False:
                errors.append(f"{at}: unknown field '{k}'")
            elif isinstance(extra, dict):
                errors += schema_errors(v, extra, root, f"{at}.{k}" if where else k)
    return errors


def setting_errors(changes: dict, where: str) -> list[str]:
    """A flow's settings against Dream's settings table (settings.SETTINGS of this checkout): every key exists, and
    every value is one Dream takes exactly as written (the right type, inside the range, one of the choices – never
    clamped or snapped)."""
    import settings                                # the table of this checkout – light, it loads no model
    errors = []
    for k, v in changes.items():
        spec = settings.SETTINGS.get(k)
        if spec is None:
            errors.append(f"{where}: Dream has no setting '{k}'")
            continue
        if type(v) is not type(spec.default) and not (spec.kind == "float" and type(v) is int):
            errors.append(f"{where}: '{k}' must be {spec.kind}")
            continue
        try:
            taken = settings.coerce(k, v)
        except (ValueError, TypeError, OverflowError):
            errors.append(f"{where}: '{k}' = {v!r} is not a value Dream takes")
            continue
        if taken != v:
            errors.append(f"{where}: '{k}' = {v!r} would become {taken!r}")
    return errors


def errors(flow, name: str | None = None) -> list[str]:
    """Everything wrong with a flow: its schema, its settings and – for a file of acceptance/flows (`name`) – that the
    file is named after the story."""
    root = schema()
    found = schema_errors(flow, root, root)
    if found or not isinstance(flow, dict):
        return found
    if name is not None and name != f"{flow['story']}.json":
        found.append(f"the file of story {flow['story']} is named {flow['story']}.json, not {name}")
    for i, step in enumerate(flow["steps"], 1):
        found += setting_errors(step.get("set", {}), f"step {i}")
        for j, variant in enumerate(step.get("compare", ()), 1):
            found += setting_errors(variant["set"], f"step {i}, variant {j}")
    return found


def load(arg: str) -> dict:
    """A flow by its story number ("282", "#282") or its path. ValueError with every problem when it is not valid."""
    path = arg if arg.endswith(".json") else os.path.join(FLOWS, f"{arg.lstrip('#')}.json")
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    with open(path, encoding="utf-8") as f:
        flow = json.load(f)
    found = errors(flow, os.path.basename(path) if os.path.dirname(os.path.abspath(path)) == FLOWS else None)
    if found:
        raise ValueError("; ".join(found))
    return flow


def available() -> list[int]:
    """The stories that have a flow in this checkout."""
    if not os.path.isdir(FLOWS):
        return []
    return sorted(int(n[:-5]) for n in os.listdir(FLOWS) if re.fullmatch(r"\d+\.json", n))


def keys(flow: dict) -> list[str]:
    """Every setting the flow names, in the order it first names them."""
    seen: dict = {}
    for step in flow["steps"]:
        for changes in [step.get("set", {})] + [v["set"] for v in step.get("compare", ())]:
            seen.update(dict.fromkeys(changes))
    return list(seen)


def target(flow: dict, index: int, variant: int, start: dict) -> dict:
    """The values of every setting the flow names, as step `index` (0-based) with its variant wants them."""
    want = {k: start[k] for k in keys(flow) if k in start}
    for step in flow["steps"][:index + 1]:
        want.update(step.get("set", {}))
    variants = flow["steps"][index].get("compare")
    if variants:
        want.update(variants[min(max(variant, 0), len(variants) - 1)]["set"])
    return want


def restore_safe(now: dict, start: dict, sent: dict) -> dict:
    """The careful part of `restore` for a run that was cut off and is found later: only what the runner itself set
    and what still stands as it set it – whatever was changed since (by the owner, days later) stays."""
    return {k: start[k] for k, v in sent.items() if k in now and k in start and now[k] == v and start[k] != v}


def restore(now: dict, start: dict, touched=()) -> dict:
    """What brings Dream back to `start`: every setting that differs now, except the owner's setup (KEEP) – unless the
    runner itself set it (`touched`)."""
    return {k: v for k, v in start.items() if k in now and now[k] != v and (k not in KEEP or k in touched)}
