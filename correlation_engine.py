#!/usr/bin/env python3
"""Golden-Run Correlation Engine"""
import argparse,json,os,sys,time,hashlib,logging
from datetime import datetime,timezone;from pathlib import Path;import numpy as np
from data_schemas import validate_data,SimulatedResultSchema,RadiationResultSchema
from statistical_analysis import *
from report_generator import CorrelationReportGenerator
logging.basicConfig(level=logging.INFO,format="%(asctime)s [%(levelname)s] %(message)s",datefmt="%H:%M:%S")
log=logging.getLogger("corr")
OUT=os.environ.get("CORRELATION_OUTPUT","./correlation_results")

class Engine:
    def __init__(self,sim,rad,out=OUT,conf=0.95,minn=30):
        self.sp=Path(sim);self.rp=Path(rad);self.od=Path(out);self.conf=conf;self.minn=minn
        self.rid=hashlib.sha256(f"c-{time.time()}".encode()).hexdigest()[:12]
        self.sim=json.load(open(self.sp));self.rad=json.load(open(self.rp))
        validate_data(self.sim,SimulatedResultSchema,"sim");validate_data(self.rad,RadiationResultSchema,"rad")
        self.R={"run_id":self.rid,"timestamp":datetime.now(timezone.utc).isoformat(),"configuration":{"sim":str(sim),"rad":str(rad)},"data_summary":{},"correlation":{},"agreement":{},"statistical_tests":{},"certification_assessment":{}}
    def run(self):
        log.info(f"=== Golden-Run Correlation {self.rid} ===");self._sum();sm,rm=self._ext();self._cor(sm,rm);self._agr(sm,rm);self._tst(sm,rm);self._cert();self._save();self._rpt()
        v=self.R["certification_assessment"].get("overall_verdict","?");log.info(f"=== Verdict: {v} ===");return self.R
    def _sum(self):
        s=self.sim;r=self.rad
        self.R["data_summary"]={"sim":{"campaigns":len(s.get("campaigns",[])),"faults":sum(c.get("injection",{}).get("total_faults",0) for c in s.get("campaigns",[]))},"rad":{"runs":len(r.get("beam_runs",[])),"facility":r.get("metadata",{}).get("facility","?"),"seus":sum(run.get("seus_observed",0) for run in r.get("beam_runs",[]))}}
    def _ext(self):
        sm={"det":[],"area":[]};rm={"det":[],"area":[]}
        for c in self.sim.get("campaigns",[]): sm["det"].append(c.get("injection",{}).get("detection_rate_pct",0));sm["area"].append(c.get("synthesis",{}).get("area_overhead_pct",0))
        for r in self.rad.get("beam_runs",[]): obs=r.get("seus_observed",1);rm["det"].append(r.get("seus_detected",0)/obs*100 if obs>0 else 0);rm["area"].append(r.get("area_overhead_pct",0))
        mx=max(len(sm["det"]),len(rm["det"]))
        for k in sm:
            while len(sm[k])<mx: sm[k].append(np.nan)
            while len(rm[k])<mx: rm[k].append(np.nan)
        return sm,rm
    def _cor(self,s,r):
        sd=np.array(s["det"]);rd=np.array(r["det"]);m=~(np.isnan(sd)|np.isnan(rd));sd=sd[m];rd=rd[m]
        if len(sd)<2: self.R["correlation"]={"status":"INSUFFICIENT"};return
        pr,pp=pearson_correlation(sd,rd);sr,sp=spearman_correlation(sd,rd);kt,kp=kendall_tau(sd,rd);reg=regression_analysis(sd,rd)
        self.R["correlation"]={"sample_size":len(sd),"pearson":{"r":round(pr,6),"p_value":round(pp,8),"significant":pp<0.05},"spearman":{"rho":round(sr,6),"p_value":round(sp,8)},"kendall":{"tau":round(kt,6),"p_value":round(kp,8)},"regression":{"slope":round(reg["slope"],6),"r_squared":round(reg["r_squared"],6),"slope_deviation_from_ideal":round(abs(reg["slope"]-1.0),6)}}
    def _agr(self,s,r):
        sd=np.array(s["det"]);rd=np.array(r["det"]);m=~(np.isnan(sd)|np.isnan(rd));sd=sd[m];rd=rd[m]
        if len(sd)<2: self.R["agreement"]={"status":"INSUFFICIENT"};return
        mae=mean_absolute_error(sd,rd);rmse=root_mean_square_error(sd,rd);ba=bland_altman_analysis(sd,rd);d=cohens_d_effect_size(sd,rd)
        self.R["agreement"]={"mean_absolute_error":round(mae,4),"root_mean_square_error":round(rmse,4),"bland_altman":{"mean_difference":round(ba["mean_diff"],4),"upper_loa":round(ba["upper_loa"],4),"lower_loa":round(ba["lower_loa"],4)},"cohens_d":round(d,4)}
    def _tst(self,s,r):
        sd=np.array(s["det"]);rd=np.array(r["det"]);m=~(np.isnan(sd)|np.isnan(rd));sd=sd[m];rd=rd[m]
        if len(sd)<3: self.R["statistical_tests"]={"status":"INSUFFICIENT"};return
        ks_s,ks_p=kolmogorov_smirnov_test(sd,rd);ci=confidence_interval_95(sd-rd)
        self.R["statistical_tests"]={"ks":{"stat":round(ks_s,6),"p":round(ks_p,8),"equal":ks_p>=0.05},"ci":{"mean":round(ci["mean"],4),"lower":round(ci["lower"],4),"upper":round(ci["upper"],4),"includes_zero":ci["lower"]<=0<=ci["upper"]},"n":len(sd)}
    def _cert(self):
        c=self.R.get("correlation",{});a=self.R.get("agreement",{});t=self.R.get("statistical_tests",{});sc={}
        pr=abs(c.get("pearson",{}).get("r",0));sc["correlation"]={"score":"PASS" if pr>=0.85 else "FAIL","value":pr,"threshold":0.85}
        mae=a.get("mean_absolute_error",999);sc["agreement_mae"]={"score":"PASS" if mae<=1.0 else "FAIL","value":mae,"threshold":1.0}
        ba=abs(a.get("bland_altman",{}).get("mean_difference",999));sc["ba_bias"]={"score":"PASS" if ba<=1.0 else "FAIL","value":ba,"threshold":1.0}
        sd=c.get("regression",{}).get("slope_deviation_from_ideal",999);sc["regression"]={"score":"PASS" if sd<=0.15 else "FAIL","value":sd,"threshold":0.15}
        fc=sum(1 for v in sc.values() if v["score"]=="FAIL")
        ov="CERTIFICATION_READY" if fc==0 else "MARGINAL" if fc<=1 else "NOT_READY"
        rec={"CERTIFICATION_READY":"Meets aerospace standards. Ready for NASA/ESA review.","MARGINAL":"Additional beam testing recommended.","NOT_READY":"Major gaps. Investigation needed."}
        self.R["certification_assessment"]={"criteria":sc,"overall_verdict":ov,"fail_count":fc,"recommendation":rec.get(ov,"")}
    def _save(self):
        self.od.mkdir(parents=True,exist_ok=True);json.dump(self.R,open(self.od/f"correlation_{self.rid}.json","w"),indent=2,default=str)
    def _rpt(self):
        CorrelationReportGenerator(self.R).generate(self.od/f"correlation_report_{self.rid}.html")

def main():
    p=argparse.ArgumentParser();p.add_argument("--simulated",required=True);p.add_argument("--radiation",required=True);p.add_argument("--output",default=OUT)
    a=p.parse_args();r=Engine(a.simulated,a.radiation,a.output).run();return 0 if r["certification_assessment"]["overall_verdict"]!="NOT_READY" else 1
if __name__=="__main__": sys.exit(main())
