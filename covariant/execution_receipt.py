"""Experimental execution evidence commitment; no authentication or timing proof."""
import re
from iel1_core import State, Transition, apply, admissible, commit_entry, canonical_json

SCHEMA = "iel-execution-evidence/1"
FIELDS = {"passport","environment","origin","event","route","elapsed_ns"}

def evaluate(passport, environment, events):
    if type(passport) is not str or not re.fullmatch(r"[0-9a-f]{64}",passport):
        raise ValueError("invalid passport")
    if type(environment) is not str or not 1 <= len(environment) <= 256:
        raise ValueError("invalid environment")
    if type(events) is not list or len(events)>4096:
        raise ValueError("invalid event list")
    state = State(42,0,0)
    head = "0"*64
    records = []
    seen = {}
    for ev in events:
        if type(ev) is not dict or set(ev)!=FIELDS:
            raise ValueError("invalid evidence fields")
        if ev["passport"]!=passport or ev["environment"]!=environment:
            raise ValueError("incompatible evidence")
        if any(type(ev[k]) is not str or not 1<=len(ev[k])<=256 for k in ("origin","event","route")):
            raise ValueError("invalid evidence identity")
        if type(ev["elapsed_ns"]) is not int or not 0<=ev["elapsed_ns"]<=10**15:
            raise ValueError("invalid elapsed time")
        key = (ev["origin"],ev["event"])
        if key in seen:
            if seen[key]!=ev:
                raise ValueError("conflicting evidence")
            continue
        seen[key]=dict(ev)
        tau = Transition({"type":SCHEMA,"evidence":dict(ev)},1)
        nxt = apply(state,tau)
        if not admissible(state,nxt):
            raise ArithmeticError("IEL invariant violation")
        entry = commit_entry(len(records)+1,head,nxt,tau)
        records.append({"tau":tau.to_dict(),"state_after":nxt.to_dict(),"entry":entry.to_dict()})
        state,head = nxt,entry.commit_hash
    return {"schema":SCHEMA,"passport":passport,"environment":environment,"records":records,"head":head}

def replay(passport, environment, certificate, expected_head):
    events = [r["tau"]["payload"]["evidence"] for r in certificate["records"]]
    actual = evaluate(passport,environment,events)
    if canonical_json(actual)!=canonical_json(certificate) or actual["head"]!=expected_head:
        raise ValueError("receipt or retained head mismatch")
    return actual
