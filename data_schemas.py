#!/usr/bin/env python3
"""Data Schemas for Correlation Engine"""
SimulatedResultSchema={"type":"object","required":["metadata","campaigns"],"properties":{"metadata":{"type":"object","required":["framework_version","timestamp"]},"campaigns":{"type":"array"}}}
RadiationResultSchema={"type":"object","required":["metadata","beam_runs"],"properties":{"metadata":{"type":"object","required":["facility","particle_type","energy_mev"]},"beam_runs":{"type":"array"}}}
def validate_data(data,schema,label="data"):
    if not isinstance(data,dict): raise ValueError(f"{label}: Expected dict")
    for f in schema.get("required",[]):
        if f not in data: raise ValueError(f"{label}: Missing '{f}'")
    for k,ss in schema.get("properties",{}).items():
        if k in data and isinstance(ss,dict) and "required" in ss and isinstance(data[k],dict):
            for r in ss["required"]:
                if r not in data[k]: raise ValueError(f"{label}.{k}: Missing '{r}'")
    return True
